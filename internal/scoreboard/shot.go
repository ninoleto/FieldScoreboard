package scoreboard

import (
	"encoding/json"
	"errors"
	"time"
)

const maxShotSeconds = 3600

type ShotPresets [3]int

func defaultShotPresets() ShotPresets { return ShotPresets{14, 25, 28} }

// Decoding straight into an array would silently discard a fourth value.
func (p *ShotPresets) UnmarshalJSON(data []byte) error {
	var seconds []int
	if err := json.Unmarshal(data, &seconds); err != nil || len(seconds) != len(p) {
		return errors.New("expected exactly three shot presets in whole seconds")
	}
	copy(p[:], seconds)
	return nil
}

func (a *App) SetShotPresets(seconds ShotPresets) error {
	return a.updateConfig(func(c *Config) error {
		c.ShotPresets = seconds
		return nil
	})
}

func (a *App) matchRemainingLocked(now time.Time) time.Duration {
	v := a.main.value(now)
	if a.main.Direction == "up" {
		return a.main.Duration - v
	}
	return v
}

func (a *App) autoHideShotLocked(now time.Time) bool {
	remaining := a.matchRemainingLocked(now)
	return a.cfg.ShotAutoHide && (remaining <= 0 || a.shot.value(now) >= remaining)
}

// Runtime only. A single completed OCR response is one observation, regardless
// of the number of browsers, subscribers or calls to State.
type shotProtection struct {
	latched       bool
	period        int
	low, previous time.Duration
	havePrevious  bool
}

// Track a confirmed reference even before hiding. A single bad period on
// either side of the boundary must not turn a correction into an advance.
// Zero means unconfirmed and is never a valid game period.
type periodEvidence struct {
	previous, confirmed int
}

func (e *periodEvidence) observe(period int) {
	if period != 0 && period == e.previous {
		e.confirmed = period
	}
	e.previous = period
}

func (a *App) latchShotLocked(now time.Time) {
	p := &a.ocr.protection
	if p.latched || !a.cfg.ShotOCRProtection || !a.ocrFollowingLocked("main") || !a.ocrFollowingLocked("shot") {
		return
	}
	if a.ocr.targets["main"].valid && a.ocr.targets["shot"].valid && a.autoHideShotLocked(now) {
		*p = shotProtection{latched: true, period: a.ocr.periodPair.confirmed, low: max(0, a.matchRemainingLocked(now))}
	}
}

// A reset must survive two polls, allowing a stopped clock or up to two
// seconds of normal countdown. Lower the reference only after two readings
// so that one spurious zero cannot turn a normal countdown into a reset.
func (p *shotProtection) matchReset(remaining, duration time.Duration) bool {
	previous, consecutive := p.previous, p.havePrevious
	p.previous, p.havePrevious = remaining, true
	if !consecutive {
		return false
	}
	p.low = min(p.low, max(previous, remaining))
	rise := min(30*time.Second, duration/2)
	return remaining >= p.low+rise && previous >= remaining && previous-remaining <= 2*time.Second
}

// Evaluate after all seven targets, never between updates of the two clocks.
// Rejected, stale and missing observations cannot confirm a transition.
func (a *App) observeShotProtectionLocked(ticket ocrTicket, now time.Time) {
	p := &a.ocr.protection
	accepted := func(target string) bool {
		t := a.ocr.targets[target]
		return t.Following && t.valid && ticket.revisions[target] == t.revision
	}
	period := 0
	if accepted("period") {
		period = a.cfg.Period
	}
	a.ocr.periodPair.observe(period)
	if p.latched {
		if p.period == 0 {
			p.period = a.ocr.periodPair.confirmed
		}
		reset := false
		if accepted("main") {
			reset = p.matchReset(max(0, a.matchRemainingLocked(now)), a.main.Duration)
		} else {
			p.havePrevious = false
		}
		if reset || a.ocr.periodPair.confirmed > p.period {
			*p = shotProtection{}
		}
	}
	// The new period can itself satisfy auto-hide, especially at zero.
	if !p.latched && accepted("main") && accepted("shot") {
		a.latchShotLocked(now)
	}
}
