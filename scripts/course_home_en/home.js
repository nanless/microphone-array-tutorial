(() => {
  const peer = document.querySelector(".course-lang");
  if (peer && !peer.dataset.langPeer) {
    const peerURL = new URL(peer.href, location.href);
    const overviewAnchors = new Set(["main-content", "demo-listening", "audio-assets"]);
    function keepCoursePosition() {
      let anchor = location.hash.slice(1);
      try {
        anchor = decodeURIComponent(anchor);
      } catch {
        // A literal percent sign is also valid in an element ID.
      }
      const section = document.getElementById(anchor);
      const sharedSection = section && (section.closest(".course") || overviewAnchors.has(anchor));
      peerURL.hash = sharedSection ? encodeURIComponent(anchor) : "";
      peer.href = peerURL.href;
    }
    keepCoursePosition();
    window.addEventListener("hashchange", keepCoursePosition);
  }

  const scene = document.querySelector(".course-demo");
  const switches = scene.querySelector(".course-switch");
  const arrival = scene.querySelector(".course-arrival");
  const sources = [...scene.querySelectorAll("[data-course-source]")];
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const replay = scene.querySelector("[data-course-replay]");
  const modeNotes = {
    mvdr: "In this example, MVDR preserves the amplitude and phase of A at −35° and reduces the response toward B at +30°.",
    left: "Delay-and-sum aligns the arrivals of A (M1→M4) and averages the four channels. Some of B remains. White noise gain is 6.02 dB.",
    right: "Delay-and-sum now aligns B at +30° (M4→M3→M2→M1). A remains misaligned, and its attenuation depends on frequency.",
  };
  switches.hidden = false;

  function animate() {
    scene.classList.remove("course-playing");
    if (reduced.matches) return;
    void scene.offsetWidth;
    scene.classList.add("course-playing");
  }

  function motionPreferenceChanged() {
    replay.hidden = reduced.matches;
    animate();
  }

  for (const button of sources) {
    button.addEventListener("click", () => {
      const side = button.dataset.courseSource;
      scene.dataset.source = side;
      for (const option of sources) option.setAttribute("aria-pressed", String(button === option));
      arrival.textContent = modeNotes[side] || modeNotes.mvdr;
      animate();
    });
  }
  replay.addEventListener("click", animate);
  reduced.addEventListener("change", motionPreferenceChanged);
  motionPreferenceChanged();

  const localization = document.querySelector(".course-localization");
  const scanSwitch = localization.querySelector(".course-scan-switch");
  const scanResult = localization.querySelector(".course-scan-result");
  const scanOptions = [...scanSwitch.querySelectorAll("[data-course-scan]")];
  const scanLabels = {
    a: "A · Est. 35°, Optical Truth 34.4°",
    b: "B · Est. 16°, Optical Truth 18.5°",
  };
  scanSwitch.hidden = false;
  for (const button of scanOptions) {
    button.addEventListener("click", () => {
      const source = button.dataset.courseScan;
      localization.dataset.scan = source;
      for (const option of scanOptions) option.setAttribute("aria-pressed", String(option === button));
      scanResult.textContent = scanLabels[source];
    });
  }

  const clips = [...document.querySelectorAll(".course-audio-grid audio")];
  for (const clip of clips) {
    clip.addEventListener("play", () => {
      for (const other of clips) if (other !== clip) other.pause();
    });
  }

  const jumps = document.querySelector(".course-audio-jumps");
  const seekStatus = jumps.querySelector(".course-seek-status");
  const seekTimeLimit = 10000;
  const timedOutTracks = new WeakSet();
  let activeSeek;

  function settleTrack(seek, clip, reached) {
    if (seek !== activeSeek || !seek.pending.delete(clip)) return;
    if (reached) seek.reached.add(clip);
    if (seek.pending.size) return;

    clearTimeout(seek.timer);
    activeSeek = undefined;
    const matched = [...seek.reached].filter(track => !track.error).length;
    if (matched === clips.length) {
      seekStatus.textContent = `Moved all three tracks to ${seek.label} s. Press Play on any track to compare.`;
    } else if (matched > 0) {
      const unanswered = clips.filter(track => !seek.reached.has(track) || track.error);
      const names = unanswered.map(track =>
        document.getElementById(track.getAttribute("aria-labelledby")).textContent
      );
      seekStatus.textContent = `Could not move ${names.join(", ")} to ${seek.label} s. You can play the tracks that reached it or try the jump again.`;
    } else {
      seekStatus.textContent = `The tracks could not reach ${seek.label} s. Try the jump again or use the player’s seek bar.`;
    }
  }

  function seekWhenReady(clip) {
    const seek = activeSeek;
    if (!seek?.pending.has(clip) || clip.error || clip.seeking) return false;
    const ranges = clip.seekable;
    for (let i = 0; i < ranges.length; i += 1) {
      if (ranges.start(i) <= seek.seconds && seek.seconds <= ranges.end(i)) {
        if (Math.abs(clip.currentTime - seek.seconds) < 0.01) {
          settleTrack(seek, clip, true);
        } else {
          clip.currentTime = seek.seconds;
        }
        return true;
      }
    }
    return false;
  }

  for (const clip of clips) {
    for (const event of ["loadedmetadata", "progress", "canplay", "canplaythrough", "seeked"]) {
      clip.addEventListener(event, () => seekWhenReady(clip));
    }
    clip.addEventListener("error", () => {
      if (activeSeek && clip.error) settleTrack(activeSeek, clip, false);
    });
  }

  jumps.hidden = false;
  for (const button of jumps.querySelectorAll("[data-course-seek]")) {
    button.addEventListener("click", () => {
      if (activeSeek) clearTimeout(activeSeek.timer);
      const label = button.dataset.courseSeek;
      const seek = {label, seconds: Number(label), pending: new Set(clips), reached: new Set()};
      activeSeek = seek;
      seek.timer = setTimeout(() => {
        if (seek !== activeSeek) return;
        for (const clip of seek.pending) {
          timedOutTracks.add(clip);
          settleTrack(seek, clip, false);
        }
      }, seekTimeLimit);
      seekStatus.textContent = `Seeking to ${label} s…`;
      for (const clip of clips) {
        clip.pause();
        const timedOut = timedOutTracks.delete(clip);
        if (seekWhenReady(clip)) continue;
        // A stalled range request can leave seeking true with no MediaError.
        // Restart only a still-unavailable track after an explicit retry.
        if (timedOut || ((clip.error || clip.readyState === 0) &&
            clip.networkState !== HTMLMediaElement.NETWORK_LOADING)) {
          clip.preload = "auto";
          clip.load();
        }
      }
    });
  }
})();
