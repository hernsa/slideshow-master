"""Exercise the actual PowerPoint slide-show navigation before publication."""
import time


def verify_playback(pres, output, timeout=15):
    import json
    rows = []
    settings = pres.SlideShowSettings
    settings.ShowType = 2  # Windowed; do not take over the monitor.
    settings.AdvanceMode = 1  # Manual navigation.
    settings.ShowWithAnimation = True
    settings.RangeType = 1
    window = settings.Run()
    try:
        view = window.View
        for index in range(1, pres.Slides.Count + 1):
            if view.Slide.SlideIndex != index:
                raise RuntimeError("Slide show skipped or failed to advance to slide " + str(index))
            slide = pres.Slides(index)
            settle = float(slide.SlideShowTransition.Duration)
            animation_end = 0.0
            for effect in slide.TimeLine.MainSequence:
                timing = effect.Timing
                if timing.TriggerType not in (2, 3):
                    raise ValueError("Playback has an interactive animation")
                duration = float(timing.Duration)
                delay = float(timing.TriggerDelayTime)
                if min(duration, delay) < 0 or duration + delay > timeout:
                    raise ValueError("Animation exceeds playback time budget")
                animation_end = (animation_end if timing.TriggerType == 3 else 0) + duration + delay
                settle = max(settle, animation_end)
            if settle > timeout:
                raise ValueError("Transition exceeds playback time budget")
            time.sleep(settle + .25)
            row = {"slide": index, "settled_seconds": settle, "next": None}
            if index < pres.Slides.Count:
                view.Next()
                deadline = time.monotonic() + timeout
                while view.Slide.SlideIndex == index and time.monotonic() < deadline:
                    time.sleep(.05)
                row["next"] = view.Slide.SlideIndex
                if row["next"] != index + 1:
                    raise RuntimeError("Next consumed an animation or skipped a page")
            rows.append(row)
    finally:
        window.View.Exit()
    output.write_text(json.dumps({"navigation_verified": True, "slides": rows}, indent=2), encoding="utf-8")
