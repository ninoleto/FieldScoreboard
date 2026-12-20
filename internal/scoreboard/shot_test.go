package scoreboard

import (
	"encoding/json"
	"errors"
	"os"
	"strings"
	"testing"
	"time"
)

func TestShotPresetLegacyValidationAndPersistence(t *testing.T) {
	a := appForTest(t)
	want := ShotPresets{14, 25, 28}
	if s := a.State(); s.ShotPresets != want || s.ShotOCRProtection || s.ShotOCRLatched {
		t.Fatal("incorrect new configuration defaults")
	}
	data, err := os.ReadFile(a.path)
	if err != nil {
		t.Fatal(err)
	}
	var legacy map[string]json.RawMessage
	if err := json.Unmarshal(data, &legacy); err != nil {
		t.Fatal(err)
	}
	delete(legacy, "shot_presets")
	legacy["shot_duration"] = json.RawMessage("19")
	data, err = json.Marshal(legacy)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(a.path, data, 0600); err != nil {
		t.Fatal(err)
	}
	c, err := LoadOrCreate(a.path)
	if err != nil || c.ShotPresets != want || c.ShotDuration != 19 || c.ShotOCRProtection {
		t.Fatal("legacy configuration", err)
	}
	a, err = NewApp(c, a.path)
	if err != nil {
		t.Fatal(err)
	}
	srv, err := NewServer(a)
	if err != nil {
		t.Fatal(err)
	}
	post := func(path, body, token string, code int) {
		t.Helper()
		if got := apiCall(t, srv.Handler(), "/api/"+path, "POST", body, true, token).Code; got != code {
			t.Fatalf("%s %s: got %d, want %d", path, body, got, code)
		}
	}
	set := `{"seconds":[1,3600,1]}`
	enable := `{"field":"shot_ocr_protection","value":true}`
	post("shot-presets", set, "", 401)
	post("game", enable, "", 401)
	for _, invalid := range []string{"null", "[]", "[1,2]", "[1,2,3,4]", "[0,2,3]", "[1,-1,3]", "[1,2,3601]", "[1,2,3.5]", "[1,null,3]"} {
		post("shot-presets", `{"seconds":`+invalid+`}`, c.Token, 400)
	}
	post("shot-presets", `{}`, c.Token, 400)
	post("game", `{"field":"shot_ocr_protection","value":null}`, c.Token, 400)
	if a.State().ShotPresets != want {
		t.Fatal("invalid update changed presets")
	}
	// A saved set matching the first candidate's defaults is still explicit.
	post("shot-presets", `{"seconds":[14,24,30]}`, c.Token, 200)
	if saved, err := LoadOrCreate(a.path); err != nil || saved.ShotPresets != (ShotPresets{14, 24, 30}) {
		t.Fatal("previously saved presets changed on load", err)
	}
	post("profiles", `{"name":"old","action":"save"}`, c.Token, 200)
	for _, action := range []string{"", "start", "pause", "stop"} {
		if action != "" {
			post("clock/both/"+action, "{}", c.Token, 200)
		}
		main, shot := a.main, a.shot
		post("shot-presets", `{"seconds":[10,20,30]}`, c.Token, 200)
		post("shot-presets", set, c.Token, 200)
		if a.main != main || a.shot != shot {
			t.Fatal("saving presets changed a clock or monotonic anchor", action)
		}
	}
	post("game", enable, c.Token, 200)
	post("profiles", `{"name":"old","action":"load"}`, c.Token, 200)
	cfg, err := LoadOrCreate(a.path)
	if err != nil || cfg.ShotPresets != (ShotPresets{1, 3600, 1}) || !cfg.ShotOCRProtection || cfg.ShotDuration != 19 {
		t.Fatal("restart or profile isolation", err)
	}
	// Existing Bitfocus Companion requests carry literal durations.
	post("clock/main/start", "{}", c.Token, 200)
	post("clock/shot/set", `{"seconds":14,"direction":"down"}`, c.Token, 200)
	post("clock/shot/adjust", `{"seconds":-5}`, c.Token, 200)
	post("clock/shot/reset", "{}", c.Token, 200)
	if s := a.State(); s.Shot.State != "running" || s.Shot.DurationSeconds != 14 || s.ShotPresets != cfg.ShotPresets {
		t.Fatal("preset edits changed explicit Set/Reset")
	}
	public := apiCall(t, srv.Handler(), "/api/overlay-state", "GET", "", false, "").Body.String()
	if strings.Contains(public, "shot_ocr") || strings.Contains(public, "shot_presets") {
		t.Fatal("operator settings exposed in overlay")
	}
}

func shotSample(a *App, main, shot, period string) {
	rows := allOCR(main, shot, "0", "0")
	if period == "" {
		rows = rows[:6]
	} else {
		rows[6].Text = period
	}
	acceptAll(a, rows)
}

func shotSetting(t *testing.T, a *App, field, value string) {
	t.Helper()
	if err := a.UpdateGame(field, json.RawMessage(value)); err != nil {
		t.Fatal(err)
	}
}

func protectedApp(t *testing.T, period string) *App {
	t.Helper()
	a := appForTest(t)
	if err := a.ConnectOCR(defaultScoreSight); err != nil {
		t.Fatal(err)
	}
	shotSetting(t, a, "shot_auto_hide", "true")
	shotSetting(t, a, "shot_ocr_protection", "true")
	shotSample(a, "8:00", "30", period)
	followTarget(t, a, "main")
	followTarget(t, a, "shot")
	if period != "" {
		followTarget(t, a, "period")
	}
	return a
}

func checkVisibility(t *testing.T, a *App, visible, latched bool) {
	t.Helper()
	s := a.State()
	if s.ShotVisible != visible || s.ShotOCRLatched != latched {
		t.Fatalf("main %v, shot %v, period %d: visible %v, latched %v, want %v/%v",
			s.Main.RemainingSeconds, s.Shot.RemainingSeconds, s.Period, s.ShotVisible, s.ShotOCRLatched, visible, latched)
	}
}

func TestShotProtectionNoPeriod(t *testing.T) {
	a := protectedApp(t, "")
	shotSample(a, "30.01", "30", "")
	checkVisibility(t, a, true, false)
	shotSample(a, "25", "SHOT", "") // Held value hides normally, cannot latch.
	checkVisibility(t, a, false, false)
	shotSample(a, "24.99", "24", "")
	checkVisibility(t, a, true, false)
	shotSample(a, "24", "24", "")
	shotSample(a, "23.99", "5", "") // No intervening subscriber or State call.
	checkVisibility(t, a, false, true)
	if s := a.State(); s.Main.RemainingSeconds != 23.99 || s.Shot.RemainingSeconds != 5 || s.OCR.Targets["shot"].LastAccepted != "5" {
		t.Fatal("visibility changed authoritative values")
	}
	for _, main := range []string{"23", "8:00", "22.95", "00.01", "00.00", "8:00"} {
		shotSample(a, main, "1", "")
		for i := 0; i < 10; i++ {
			checkVisibility(t, a, false, true)
		}
	}
	a.acceptOCR(a.ocrTicketLocked(), nil, errors.New("offline"), time.Now())
	checkVisibility(t, a, false, true)
	for _, main := range []string{"8:00", "bad", "8:00", "5:00", "8:00"} {
		shotSample(a, main, "SHOT", "")
		checkVisibility(t, a, false, true)
	}
	shotSample(a, "7:59", "30", "")
	checkVisibility(t, a, true, false)
	shotSample(a, "00:00", "0", "")
	checkVisibility(t, a, false, true)
	shotSample(a, "8:00", "30", "")
	checkVisibility(t, a, false, true)
	shotSample(a, "8:00", "30", "")
	checkVisibility(t, a, true, false)
}

func TestShotProtectionPeriodAndManualChanges(t *testing.T) {
	a := protectedApp(t, "Q2")
	shotSample(a, "29", "30", "2")
	for _, period := range []string{"3", "2", "3", "bad", "3", "1", "1", "Q3"} {
		shotSample(a, "27", "14", period)
		checkVisibility(t, a, false, true)
	}
	shotSample(a, "27", "14", "3rd")
	checkVisibility(t, a, true, false)
	shotSample(a, "26", "30", "3")
	shotSample(a, "25", "3", "3")
	_ = a.TakeOCRManual("period")
	shotSetting(t, a, "period_overtime", "true")
	shotSetting(t, a, "period_format", `"quarter"`)
	checkVisibility(t, a, false, true)
	if err := a.AdjustScore("period", 1); err != nil {
		t.Fatal(err)
	}
	checkVisibility(t, a, true, false)
}

func TestShotProtectionPeriodGlitchAtBoundary(t *testing.T) {
	for _, glitch := range []string{"before", "at", "after"} {
		t.Run(glitch, func(t *testing.T) {
			a := protectedApp(t, "3")
			shotSample(a, "35", "30", "3")
			for _, phase := range []string{"before", "at", "after"} {
				period := "3"
				if phase == glitch {
					period = "1"
				}
				switch phase {
				case "before":
					shotSample(a, "31", "30", period)
				case "at":
					shotSample(a, "30", "30", period)
				case "after":
					shotSample(a, "29", "5", period)
				}
			}
			shotSample(a, "28", "5", "3")
			shotSample(a, "27", "5", "3")
			checkVisibility(t, a, false, true)
			shotSample(a, "26", "5", "4")
			checkVisibility(t, a, false, true)
			shotSample(a, "25", "5", "4")
			checkVisibility(t, a, true, false)
		})
	}
}

func TestShotProtectionGatesAndOwnership(t *testing.T) {
	a := protectedApp(t, "")
	for _, field := range []string{"shot_ocr_protection", "shot_auto_hide"} {
		shotSample(a, "20", "24", "")
		shotSample(a, "19", "4", "")
		checkVisibility(t, a, false, true)
		shotSetting(t, a, field, "false")
		checkVisibility(t, a, true, false)
		shotSample(a, "20", "24", "")
		checkVisibility(t, a, field == "shot_auto_hide", false)
		shotSetting(t, a, field, "true")
		checkVisibility(t, a, false, true)
	}
	for _, target := range []string{"main", "shot"} {
		shotSample(a, "19", "4", "")
		checkVisibility(t, a, false, true)
		if err := a.SetShotPresets(ShotPresets{12, 18, 30}); err != nil {
			t.Fatal(err)
		}
		checkVisibility(t, a, false, true)
		ticket := a.ocrTicketLocked()
		if err := a.TakeOCRManual(target); err != nil {
			t.Fatal(err)
		}
		checkVisibility(t, a, true, false)
		shotSample(a, "16", "24", "")
		checkVisibility(t, a, target == "shot", false)
		followTarget(t, a, target)
		a.acceptOCR(ticket, allOCR("8:00", "4", "0", "0"), nil, time.Now())
		checkVisibility(t, a, false, true)
	}
	a.DisconnectOCR()
	checkVisibility(t, a, true, false)
	if err := a.ConnectOCR(defaultScoreSight); err != nil {
		t.Fatal(err)
	}
	shotSample(a, "20", "24", "")
	if a.State().OCR.Following || a.State().OCR.Targets["shot"].Following {
		t.Fatal("reconnect restored ownership")
	}
}

func TestShotProtectionCountUpAndFalseZero(t *testing.T) {
	a := protectedApp(t, "")
	_ = a.TakeOCRManual("main")
	if err := a.SetClock("main", 480, "up"); err != nil {
		t.Fatal(err)
	}
	shotSample(a, "7:00", "60", "")
	followTarget(t, a, "main")
	for _, main := range []string{"8:00", "7:01", "7:02", "7:03", "0"} {
		shotSample(a, main, "2", "")
		checkVisibility(t, a, false, true)
	}
	shotSample(a, "1", "2", "")
	checkVisibility(t, a, true, false)
}

func TestShotProtectionResetConfirmation(t *testing.T) {
	for _, test := range []struct {
		duration      int
		first, second string
		reset         bool
	}{
		{480, "49.99", "49.99", false},
		{480, "50", "50", true},
		{480, "50", "51", false},
		{480, "52", "50", true},
		{480, "52.01", "50", false},
		{40, "40", "40", true},
	} {
		a := protectedApp(t, "")
		_ = a.TakeOCRManual("main")
		if err := a.SetClock("main", test.duration, "down"); err != nil {
			t.Fatal(err)
		}
		shotSample(a, "20", "20", "")
		followTarget(t, a, "main")
		shotSample(a, test.first, "4", "")
		checkVisibility(t, a, false, true)
		shotSample(a, test.second, "4", "")
		checkVisibility(t, a, test.reset, !test.reset)
	}
}

func TestShotProtectionRestartAndRetry(t *testing.T) {
	a := protectedApp(t, "2")
	shotSample(a, "20", "20", "2")
	shotSample(a, "19", "4", "2")
	checkVisibility(t, a, false, true)
	if err := a.ConnectOCR(defaultScoreSight); err != nil {
		t.Fatal(err)
	}
	checkVisibility(t, a, false, true) // Healthy Connect is idempotent.
	cfg, err := LoadOrCreate(a.path)
	if err != nil {
		t.Fatal(err)
	}
	restarted, err := NewApp(cfg, a.path)
	if err != nil {
		t.Fatal(err)
	}
	checkVisibility(t, restarted, true, false)
	if s := restarted.State(); !s.ShotOCRProtection || s.OCR.Monitoring || s.Main.State != "ready" || s.Shot.State != "ready" {
		t.Fatal("restart should only retain preferences")
	}
	a.acceptOCR(a.ocrTicketLocked(), nil, errors.New("offline"), time.Now())
	checkVisibility(t, a, false, true)
	if err := a.ConnectOCR(defaultScoreSight); err != nil {
		t.Fatal(err)
	}
	checkVisibility(t, a, true, false)
	if s := a.State(); s.Main.State != "paused" || s.Shot.State != "paused" {
		t.Fatal("explicit retry did not release clocks")
	}
}
