package scoreboard

import (
	"encoding/json"
	"errors"
	"fmt"
	"net/http/httptest"
	"reflect"
	"strings"
	"testing"
	"time"
)

func TestOCRHundredthsProductionReading(t *testing.T) {
	got, err := parseOCRObservation("main", "59.99")
	if err != nil || got.clock != 5999*10*time.Millisecond {
		t.Fatalf("production reading 59.99: got %v, %v; want exactly 59.99s", got.clock, err)
	}
}

func TestOCRHundredthsStrictInputs(t *testing.T) {
	for raw, hundredths := range map[string]int64{
		"08:24": 50400, "8:24": 50400, "59": 5900, "9": 900,
		"59.9": 5990, "9.7": 970, "59.99": 5999, "9.75": 975,
		"09.05": 905, "9.04": 904, "00.01": 1, "00.00": 0,
		"0.1": 10, "0.01": 1, "10080:00": 60480000,
	} {
		got, err := parseOCRObservation("main", raw)
		if err != nil || got.clock != time.Duration(hundredths)*10*time.Millisecond {
			t.Fatalf("%q: %v %v", raw, got, err)
		}
	}
	for _, raw := range []string{"59.999", "9.750", "60.00", "99.99", "10080:01", "10081:00", "00:60", "8:4", "008:00.01", "00:30.65", "-0.01", "+9.75", " 9.75", "9.75\n", ".75", "9.", "9..75", "9,75", "9e1", "NaN", "009.75", "Time 9.75", "９.７５"} {
		if _, err := parseOCRObservation("main", raw); err == nil {
			t.Fatal("accepted malformed/out-of-range reading", raw)
		}
	}
	for _, target := range ocrTargets {
		if target != "main" {
			if _, err := parseOCRObservation(target, "9.75"); err == nil {
				t.Fatal("hundredths changed unrelated target validation", target)
			}
		}
	}
}

func TestOCRHundredthsCountdownMatrix(t *testing.T) {
	sequence := []struct {
		raw string
		cs  int64
	}{
		{"8:00", 48000}, {"08:00", 48000}, {"01:01", 6100}, {"1:00", 6000},
		{"59.99", 5999}, {"59.98", 5998}, {"59.9", 5990}, {"30.65", 3065},
		{"10.01", 1001}, {"10.00", 1000}, {"9.99", 999}, {"9.85", 985}, {"9.8", 980}, {"9", 900}, {"09.05", 905}, {"9.04", 904}, {"00.01", 1}, {"00.00", 0}, {"0", 0}, {"10", 1000}, {"1:00", 6000}, {"8:00", 48000},
	}
	for _, output := range []string{"MM:SS", "M:SS"} {
		for _, enabled := range []bool{false, true} {
			for digits, precision := range []string{"SS", "SS.t", "SS.tt"} {
				for _, zero := range []string{"show", "hide"} {
					for _, style := range []string{"visible", "invisible", "clean"} {
						t.Run(fmt.Sprintf("%s/%v/%s/%s/%s", output, enabled, precision, zero, style), func(t *testing.T) {
							a := appForTest(t)
							value, _ := json.Marshal(output)
							if err := a.UpdateDisplay("main_clock_format", value); err != nil {
								t.Fatal(err)
							}
							minuteDigits := 2
							if output == "M:SS" {
								minuteDigits = 1
							}
							preference := OCRTimeFormatSettings{Enabled: enabled, FinalMinuteFormat: precision, FinalMinuteStyle: style, SecondLeadingZero: zero}
							if err := a.SetOCRTimeFormat(preference); err != nil {
								t.Fatal(err)
							}
							cfg, err := LoadOrCreate(a.path)
							if err != nil {
								t.Fatal(err)
							}
							restarted, err := NewApp(cfg, a.path)
							if err != nil {
								t.Fatal(err)
							}
							if s := restarted.State(); s.OCR.MainTimeFormat != preference || s.OCR.Following || s.OCR.Connection != "disconnected" || s.Main.State != "ready" {
								t.Fatal("preference combination did not survive restart", s.OCR)
							}
							if err := a.ConnectOCR(defaultScoreSight); err != nil {
								t.Fatal(err)
							}
							acceptAll(a, allOCR("8:00", "24", "7", "8"))
							followTarget(t, a, "main")
							followTarget(t, a, "home_score")
							before := a.Config()
							for _, step := range sequence {
								injectOCR(a, step.raw, "SameNoChange", time.Now())
								v := time.Duration(step.cs) * 10 * time.Millisecond
								want := fmt.Sprintf("%0*d:%02d", minuteDigits, (step.cs+99)/100/60, (step.cs+99)/100%60)
								if enabled {
									minute := fmt.Sprintf("%02d", step.cs/6000)
									if output == "M:SS" {
										minute = fmt.Sprint(step.cs / 6000)
									}
									want = minute + fmt.Sprintf(":%02d", step.cs/100%60)
									if step.cs < 6000 {
										want = fmt.Sprintf("%02d", step.cs/100)
										if zero == "hide" {
											want = fmt.Sprint(step.cs / 100)
										}
										if digits == 1 {
											want += fmt.Sprintf(".%d", step.cs/10%10)
										}
										if digits == 2 {
											want += fmt.Sprintf(".%02d", step.cs%100)
										}
										if style == "visible" {
											want = minute + ":" + want
										}
										if style == "invisible" {
											want = ":" + want
										}
									}
								}
								s := a.State()
								if s.Main.Display != want || s.Main.RemainingSeconds != float64(step.cs)/100 || s.OCR.LastAccepted != step.raw || s.Main.State != "ocr" {
									t.Fatal(step, want, s.Main, s.OCR)
								}
								if a.main.value(time.Now().Add(24*time.Hour)) != v {
									t.Fatal("independent ticks / lost precision")
								}
								if enabled && (s.Main.DisplayFractionDigits != digits || s.Main.DisplayMinuteDigits != minuteDigits || s.Main.DisplayTenths != (digits > 0) || s.Main.DisplayStyle != style) {
									t.Fatal("metadata", s.Main)
								}
								if !enabled && (s.Main.DisplayStyle != "" || s.Main.DisplayFractionDigits != 0 || s.Main.DisplayMinuteDigits != 0 || s.Main.DisplayTenths) {
									t.Fatal("manual metadata", s.Main)
								}
								srv, _ := NewServer(a)
								if srv.overlayState().Main != s.Main {
									t.Fatal("overlay mismatch")
								}
								if !reflect.DeepEqual(before, a.Config()) {
									t.Fatal("observation persisted configuration")
								}
							}
							injectOCR(a, "30.65", "Success", time.Now())
							held := a.State().Main
							for _, bad := range []scoreSightResult{{Name: "Time", Text: "59.999", State: "Success"}, {Name: "Time", Text: "0.00", State: "FailedFilter"}, {Name: "Missing", Text: "0.00", State: "Success"}} {
								results := allOCR("00.00", "14", "9", "8")
								results[0] = bad
								acceptAll(a, results)
								if s := a.State(); s.Main != held || s.OCR.LastAccepted != "30.65" || s.HomeScore != 9 {
									t.Fatal("rejection did not retain/isolate", s.Main)
								}
							}
							a.acceptOCR(a.ocrTicketLocked(), nil, errors.New("connection lost"), time.Now())
							if s := a.State(); s.Main != held || !s.OCR.Following {
								t.Fatal("connection loss")
							}
							injectOCR(a, "30.64", "Success", time.Now())
							ticket := a.ocrTicketLocked()
							a.TakeManualControl()
							a.acceptOCR(ticket, allOCR("8:00", "24", "10", "8"), nil, time.Now())
							if s := a.State(); s.Main.RemainingSeconds != 30.64 || s.Main.Display != fmt.Sprintf("%0*d:31", minuteDigits, 0) || s.Main.State != "paused" || s.Main.DisplayStyle != "" || s.HomeScore != 10 {
								t.Fatal("takeover/late response", s.Main)
							}
							a.DisconnectOCR()
							if err := a.ConnectOCR(defaultScoreSight); err != nil {
								t.Fatal(err)
							}
							acceptAll(a, allOCR("8:00", "24", "11", "8"))
							if s := a.State(); s.OCR.Following || s.Main.RemainingSeconds != 30.64 || s.Main.State != "paused" {
								t.Fatal("reconnect took ownership")
							}
							followTarget(t, a, "main")
							if a.State().Main.RemainingSeconds != 480 {
								t.Fatal("explicit follow/reset")
							}
						})
					}
				}
			}
		}
	}

}

func TestOCRHundredthsPreferencesAndLegacy(t *testing.T) {
	for _, legacy := range []string{`null`, `{"enabled":true,"final_minute_format":"SS.tt","minute_leading_zero":"hide"}`, `{"enabled":true,"final_minute_format":"SS.tt","minute_leading_zero":"show"}`, `{"enabled":false,"final_minute_format":"SS"}`, `{"enabled":true,"final_minute_format":"SS.t","final_minute_style":"invisible"}`} {
		a := appForTest(t)
		cfg := a.Config()
		cfg.OCR = &OCRSettings{Address: defaultScoreSight}
		if err := json.Unmarshal([]byte(legacy), &cfg.OCR.MainTimeFormat); err != nil {
			t.Fatal(err)
		}
		b, err := NewApp(cfg, a.path)
		if err != nil || b.State().OCR.MainTimeFormat.SecondLeadingZero != "show" {
			t.Fatal("v0.1.3 compatibility", err)
		}
	}
	for _, zero := range []string{"show", "hide"} {
		a := appForTest(t)
		want := OCRTimeFormatSettings{Enabled: true, FinalMinuteFormat: "SS.tt", FinalMinuteStyle: "invisible", SecondLeadingZero: zero}
		if err := a.SetOCRTimeFormat(want); err != nil {
			t.Fatal(err)
		}
		if err := a.SaveProfile("clock compatibility"); err != nil {
			t.Fatal(err)
		}
		if err := a.SetOCRTimeFormat(OCRTimeFormatSettings{Enabled: false, FinalMinuteFormat: "SS"}); err != nil {
			t.Fatal(err)
		}
		if s := a.State().OCR.MainTimeFormat; s.SecondLeadingZero != zero || s.FinalMinuteStyle != "invisible" {
			t.Fatal("legacy API overwrote new settings", s)
		}
		if err := a.LoadProfile("clock compatibility"); err != nil {
			t.Fatal(err)
		}
		if a.State().OCR.MainTimeFormat.Enabled {
			t.Fatal("profile overwrote preferences")
		}
		if err := a.SetOCRTimeFormat(want); err != nil {
			t.Fatal(err)
		}
		if err := a.UpdateEditorLayout(a.Config().Layout); err != nil {
			t.Fatal(err)
		}
		cfg, err := LoadOrCreate(a.path)
		if err != nil {
			t.Fatal(err)
		}
		b, err := NewApp(cfg, a.path)
		if err != nil {
			t.Fatal(err)
		}
		if s := b.State(); s.OCR.MainTimeFormat != want || s.Main.State != "ready" || s.OCR.Following || s.OCR.Connection != "disconnected" {
			t.Fatal("restart", s.OCR)
		}
		before := a.Config()
		bad := want
		bad.SecondLeadingZero = "invalid"
		if err := a.SetOCRTimeFormat(bad); err == nil || !reflect.DeepEqual(before, a.Config()) {
			t.Fatal("invalid setting mutated config")
		}
		cfg.OCR.MainTimeFormat = &bad
		if _, err := NewApp(cfg, a.path); err == nil {
			t.Fatal("invalid config accepted")
		}
	}
}

func TestOCRHundredthsAPI(t *testing.T) {
	a := appForTest(t)
	srv, _ := NewServer(a)
	for _, tc := range []struct {
		body string
		code int
	}{
		{`{"enabled":true,"final_minute_format":"SS.tt","second_leading_zero":"hide"}`, 200},
		{`{"enabled":true,"final_minute_format":"SS.tt","second_leading_zero":"yes"}`, 400},
		{`{"enabled":true,"final_minute_format":"SS.ttt"}`, 400},
		{`{"enabled":true,"final_minute_format":"SS.tt","second_leading_zero":false}`, 400},
		{`{"enabled":true,"final_minute_format":"SS.t"}`, 200},
	} {
		r := httptest.NewRequest("POST", "/api/ocr/time-format", strings.NewReader(tc.body))
		r.RemoteAddr = "127.0.0.1:1234"
		r.Header.Set("Content-Type", "application/json")
		w := httptest.NewRecorder()
		srv.Handler().ServeHTTP(w, r)
		if w.Code != tc.code {
			t.Fatal(tc, w.Code, w.Body.String())
		}
	}
	// The removed minute field is accepted from old clients without influencing
	// either the new preference or the saved Match Output format.
	r := httptest.NewRequest("POST", "/api/ocr/time-format", strings.NewReader(`{"enabled":true,"final_minute_format":"SS.tt","minute_leading_zero":"hide"}`))
	r.RemoteAddr = "127.0.0.1:1234"
	r.Header.Set("Content-Type", "application/json")
	w := httptest.NewRecorder()
	srv.Handler().ServeHTTP(w, r)
	if w.Code != 200 || strings.Contains(w.Body.String(), "minute_leading_zero") || a.State().Layout.MainClockFormat != "MM:SS" {
		t.Fatal("legacy minute setting", w.Code, w.Body.String())
	}
	if a.State().OCR.MainTimeFormat.SecondLeadingZero != "hide" {
		t.Fatal("old client lost preference")
	}
}

func TestOCRHundredthsManualFormatsAndAutoHide(t *testing.T) {
	for _, direction := range []string{"down", "up"} {
		for _, f := range []struct{ format, down, up string }{
			{"MM:SS", "00:31", "00:30"}, {"M:SS", "0:31", "0:30"},
			{"HH:MM:SS", "00:00:31", "00:00:30"}, {"SS", "31", "30"},
			{"MM:SS.t", "00:30.7", "00:30.6"},
		} {
			a := appForTest(t)
			if err := a.SetClock("main", 60, direction); err != nil {
				t.Fatal(err)
			}
			value, _ := json.Marshal(f.format)
			if err := a.UpdateDisplay("main_clock_format", value); err != nil {
				t.Fatal(err)
			}
			if err := a.ConnectOCR(defaultScoreSight); err != nil {
				t.Fatal(err)
			}
			acceptAll(a, allOCR("30.65", "24", "7", "8"))
			followTarget(t, a, "main")
			want := f.down
			if direction == "up" {
				want = f.up
			}
			if s := a.State(); s.Main.Display != want || s.Main.RemainingSeconds != 30.65 {
				t.Fatal("automatic OFF manual format", direction, f, s.Main)
			}
			setOCRFormat(t, a, true, "SS.tt")
			if a.State().Main.Display != "30.65" {
				t.Fatal("automatic rounding depends on direction")
			}
			a.TakeManualControl()
			if s := a.State(); s.Main.Display != want || s.Main.RemainingSeconds != 30.65 || s.Main.State != "paused" {
				t.Fatal("manual takeover", s.Main)
			}
		}
		a := appForTest(t)
		if err := a.SetClock("main", 60, direction); err != nil {
			t.Fatal(err)
		}
		if err := a.SetClock("shot", 30, "down"); err != nil {
			t.Fatal(err)
		}
		// Use the existing config path; visibility is derived from effective values.
		a.cfg.ShotAutoHide = true
		if err := a.ConnectOCR(defaultScoreSight); err != nil {
			t.Fatal(err)
		}
		acceptAll(a, allOCR("30.01", "30", "7", "8"))
		followTarget(t, a, "main")
		before := a.shot
		for _, raw := range []string{"30.01", "30.00", "29.99"} {
			injectOCR(a, raw, "Success", time.Now())
			visible := raw == "30.01"
			if direction == "up" {
				visible = raw == "29.99"
			}
			if a.State().ShotVisible != visible || a.shot != before {
				t.Fatal("hundredths auto-hide mutated clock/rounded value", direction, raw)
			}
		}
	}
}
