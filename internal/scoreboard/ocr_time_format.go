package scoreboard

import (
	"errors"
	"fmt"
	"regexp"
	"strconv"
	"strings"
	"time"
)

// Optional OCR presentation preferences live outside Layout and profiles.
type OCRTimeFormatSettings struct {
	Enabled           bool   `json:"enabled"`
	FinalMinuteFormat string `json:"final_minute_format"`
	FinalMinuteStyle  string `json:"final_minute_style,omitempty"`
	SecondLeadingZero string `json:"second_leading_zero,omitempty"`
}

func (s OCRTimeFormatSettings) validate() error {
	if s.FinalMinuteFormat != "" && s.FinalMinuteFormat != "SS" && s.FinalMinuteFormat != "SS.t" && s.FinalMinuteFormat != "SS.tt" {
		return errors.New("final minute format must be SS, SS.t or SS.tt")
	}
	if s.FinalMinuteStyle != "" && s.FinalMinuteStyle != "visible" && s.FinalMinuteStyle != "invisible" && s.FinalMinuteStyle != "clean" {
		return errors.New("final minute style must be visible, invisible or clean")
	}
	if s.SecondLeadingZero != "" && s.SecondLeadingZero != "show" && s.SecondLeadingZero != "hide" {
		return errors.New("second leading zero must be show or hide")
	}
	return nil
}

func (s OCRTimeFormatSettings) fractionDigits() int {
	switch s.FinalMinuteFormat {
	case "SS.t":
		return 1
	case "SS.tt":
		return 2
	default:
		return 0
	}
}

// Minute padding follows the existing Match clock Output format. Other formats
// retain the automatic two-digit minute default.
func (a *App) ocrMinuteDigitsLocked() int {
	if a.cfg.Layout.MainClockFormat == "M:SS" {
		return 1
	}
	return 2
}

func (a *App) ocrTimeFormatLocked() OCRTimeFormatSettings {
	s := OCRTimeFormatSettings{FinalMinuteFormat: "SS", FinalMinuteStyle: "clean"}
	if a.cfg.OCR != nil && a.cfg.OCR.MainTimeFormat != nil {
		s = *a.cfg.OCR.MainTimeFormat
		if s.FinalMinuteFormat == "" {
			s.FinalMinuteFormat = "SS"
		}
		if s.FinalMinuteStyle == "" {
			s.FinalMinuteStyle = "clean"
		}
	}
	if s.SecondLeadingZero == "" {
		s.SecondLeadingZero = "show"
	}
	return s
}

func (a *App) SetOCRTimeFormat(s OCRTimeFormatSettings) error {
	if s.FinalMinuteFormat == "" {
		return errors.New("final minute format must be SS, SS.t or SS.tt")
	}
	if err := s.validate(); err != nil {
		return err
	}
	a.mu.Lock()
	defer a.mu.Unlock()
	previous := a.ocrTimeFormatLocked()
	// Older clients omit the new presentation field; retain the chosen style.
	if s.FinalMinuteStyle == "" {
		s.FinalMinuteStyle = previous.FinalMinuteStyle
	}
	if s.SecondLeadingZero == "" {
		s.SecondLeadingZero = previous.SecondLeadingZero
	}
	settings := a.ocrSettingsLocked()
	settings.MainTimeFormat = &s
	// Presentation never changes recognition, ownership or in-flight revisions.
	return a.saveOCRSettingsLocked(settings)
}

// Keep integer game values and exact clock durations distinct. No float
// conversion or independent clock ticks are involved in OCR observations.
type ocrValue struct {
	number int
	clock  time.Duration
}

var ocrFinalMinutePattern = regexp.MustCompile(`^[0-5]?[0-9](\.[0-9]{1,2})?$`)

func parseOCRObservation(target, text string) (ocrValue, error) {
	if target == "main" && !strings.Contains(text, ":") {
		if !ocrFinalMinutePattern.MatchString(text) {
			return ocrValue{}, errors.New("expected M:SS / MM:SS or final-minute SS / SS.t / SS.tt (0–59.99)")
		}
		parts := strings.Split(text, ".")
		seconds, _ := strconv.Atoi(parts[0])
		value := time.Duration(seconds) * time.Second
		if len(parts) == 2 {
			fraction, _ := strconv.Atoi(parts[1])
			if len(parts[1]) == 1 {
				fraction *= 10
			}
			value += time.Duration(fraction) * 10 * time.Millisecond
		}
		return ocrValue{clock: value}, nil
	}
	value, err := parseOCRValue(target, text)
	if target == "main" || target == "shot" {
		return ocrValue{clock: time.Duration(value) * time.Second}, err
	}
	return ocrValue{number: value}, err
}

func (a *App) mainClockDisplayLocked(now time.Time) string {
	v := a.main.value(now)
	s := a.ocrTimeFormatLocked()
	if a.ocrFollowingLocked("main") && s.Enabled {
		// Truncate authoritative observations using integer arithmetic only.
		// Manual countdown rounding remains unchanged in clockDisplay.
		seconds := int64(v / time.Second)
		if v >= time.Minute {
			return fmt.Sprintf("%0*d:%02d", a.ocrMinuteDigitsLocked(), seconds/60, seconds%60)
		}
		width := 2
		if s.SecondLeadingZero == "hide" {
			width = 1
		}
		display := fmt.Sprintf("%0*d", width, seconds)
		switch s.fractionDigits() {
		case 1:
			display += fmt.Sprintf(".%d", v/(100*time.Millisecond)%10)
		case 2:
			display += fmt.Sprintf(".%02d", v/(10*time.Millisecond)%100)
		}
		switch s.FinalMinuteStyle {
		case "visible":
			display = strings.Repeat("0", a.ocrMinuteDigitsLocked()) + ":" + display
		case "invisible":
			display = ":" + display
		}
		return display
	}
	return clockDisplay(v, a.cfg.Layout.MainClockFormat, a.main.Direction)
}
