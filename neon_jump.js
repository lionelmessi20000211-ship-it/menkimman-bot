(() => {
  const shell = document.getElementById("arcade"),
    root = document.getElementById("nj"),
    parentDoc = document;
  const group = telegramStartParam.startsWith("njg_")
    ? telegramStartParam.slice(4)
    : "";
  let cleanup = null;
  function stop() {
    cleanup?.();
    cleanup = null;
    root.replaceChildren();
    shell.classList.remove("jumping");
  }
  shell.addEventListener("clubexit", stop);
  shell.addEventListener("close", stop);
  window.openJump = () => {
    stop();
    shell.classList.add("jumping");
    const style = document.createElement("style");
    style.textContent =
      "#arcade.jumping{width:min(100vw,58dvh,540px);max-width:100vw;max-height:100dvh;padding:0;border:0;background:#030517;overflow:hidden}#arcade.jumping header{margin:0;padding:3px 9px;height:52px}#arcade.jumping iframe{width:100%;height:calc(100dvh - 52px);max-height:1020px;display:block;border:none}";
    const frame = document.createElement("iframe");
    frame.title = "Neon Jump";
    frame.onload = () => {
      if (frame.isConnected && frame.contentDocument.getElementById("field"))
        cleanup = mount(frame.contentWindow, frame.contentDocument);
    };
    frame.srcdoc = `<!doctype html><html lang="uz"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Neon Jump · Qator</title>
<style>
*{box-sizing:border-box;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;touch-action:none;-webkit-tap-highlight-color:transparent}
body{margin:0;background:#030517;color:white;height:100vh;height:100dvh;display:grid;place-items:center;font:600 16px system-ui}
main{position:relative;width:min(100vw,65dvh);height:100dvh;overflow:hidden;background:#131036}
canvas{width:100%;height:100%;display:block}
button{font:inherit;color:white;cursor:pointer;background:#121432ca;border:1px solid #c8dfff52;border-radius:24px;height:46px;padding:0 15px}
button:active{transform:scale(.96)}
nav{position:absolute;top:max(14px,env(safe-area-inset-top));left:4%;right:4%;display:flex;justify-content:space-between;pointer-events:none}button{pointer-events:auto}
nav button{width:46px;padding:0;font-size:19px}
section{position:absolute;bottom:0;width:100%;background:linear-gradient(transparent,#040722ef 21%,#05081e);padding:13% 6% max(20px,env(safe-area-inset-bottom));text-align:center}
h2{font-size:clamp(19px,3.2vh,28px);margin:0}p{font-size:clamp(13px,1.9vh,16px);font-weight:500;line-height:1.45;color:#c7d3ef;margin:8px auto 15px;max-width:360px}
#go{width:100%;color:#062435;background:linear-gradient(110deg,#99ffde,#19e6d2);font-size:18px;font-weight:800;box-shadow:0 0 24px #00ffd22b;height:52px;border-radius:17px}
#extra{margin-top:9px;font-size:14px;height:40px}
#teamPlay{width:100%;margin-top:10px;background:#26234b;border-color:#8c7afb;height:43px}#buttons{display:flex;gap:7px;margin-top:8px}#buttons button{flex:1;font-size:14px;padding:0}
[hidden]{display:none!important}section{max-height:95%;overflow:auto;touch-action:pan-y}
#ranks{max-height:29vh;overflow:auto;touch-action:pan-y;font-size:14px;text-align:left;line-height:2;white-space:pre-line;margin:10px;background:#090b26e8;padding:8px;border-radius:12px;overflow-wrap:anywhere}
#status{font-size:13px;color:#ffe292}button:disabled{opacity:.55}
</style>
<main><canvas id="field" width="880" height="1640" aria-label="Sakrash uchun bosib turing va qo‘yib yuboring"></canvas><nav><button id="sound" aria-label="Ovoz">♫</button><button id="pause" aria-label="Pauza">Ⅱ</button></nav><section id="panel"><h2 id="title"></h2><p id="desc"></p><button id="go"></button><button id="extra" hidden></button><button id="teamPlay">Guruhda o‘ynash</button><div id="buttons"><button id="rank">Reyting</button><button id="invite">Taklif qilish</button></div>
<div id="ranks" hidden></div><div id="status" role="status"></div></section></main>
</html>`;
    root.append(style, frame);
  };
  function mount(window, document) {
    const $ = (id) => document.getElementById(id),
      c = $("field"),
      g = c.getContext("2d"),
      bg = new Image(),
      sky = document.createElement("canvas"),
      b = sky.getContext("2d");
    sky.width = 440;
    sky.height = 820;
    let lite = navigator.deviceMemory <= 4 || navigator.hardwareConcurrency <= 4;
    function resolution(scale) {
      c.width = 440 * scale;
      c.height = 820 * scale;
      g.setTransform(scale,0,0,scale,0,0);
    }
    resolution(lite ? 1.25 : 1.75);
    const pi = Math.PI,
      clamp = (x, a = 0, z = 1) => Math.min(z, Math.max(a, x)),
      rand = (a, z) => a + Math.random() * (z - a);
    const themes = [
        "Shafaq",
        "Neon shahar",
        "Koinot",
        "Lava",
        "Muzlik",
        "Qora tuynuk",
      ],
      limits = [0, 25, 50, 100, 150, 200],
      colors = [
        "#37ffda",
        "#ffc344",
        "#ff4e72",
        "#79e6ff",
        "#c283ff",
        "#fbf278",
        "#ff87ff",
      ],
      names = [
        "",
        "Oltin ×2",
        "2 soniya",
        "Muz",
        "Harakat",
        "Energiya",
        "Kristall +3",
      ];
    function oval(ctx, x, y, r, h, col) {
      ctx.beginPath();
      ctx.ellipse(x, y, r, h, 0, 0, pi * 2);
      ctx.fillStyle = col;
      ctx.fill();
    }
    function E(...a) {
      oval(g, ...a);
    }
    function paint(ctx, x, y, X, Y, ...cs) {
      let f = ctx.createLinearGradient(x, y, X, Y);
      cs.forEach((v, i) => f.addColorStop(i / (cs.length - 1), v));
      return f;
    }
    function glow(ctx, x, y, r, col) {
      let f = ctx.createRadialGradient(x, y, 0, x, y, r);
      f.addColorStop(0, col);
      f.addColorStop(1, col.slice(0, 7) + "00");
      oval(ctx, x, y, r, r, f);
    }
    function text(str, x, y, size, col = "white", w = 800) {
      g.font = w + " " + size + "px system-ui";
      g.textAlign = "center";
      g.fillStyle = col;
      g.shadowColor = "#040620";
      g.shadowBlur = lite ? 0 : 6;
      g.fillText(str, x, y);
      g.shadowBlur = 0;
    }
    function scene(k) {
      b.fillStyle = paint(
        b,
        0,
        0,
        0,
        820,
        "#03051b",
        ["#653998", "#622469", "#27186b", "#c13923", "#2984aa", "#48067a"][k],
        "#06071c",
      );
      b.fillRect(0, 0, 440, 820);
      if (bg.naturalWidth && [0, 3, 4].includes(k)) {
        b.save();
        b.filter = [
          "none",
          "",
          "",
          "hue-rotate(92deg) saturate(1.8)",
          "hue-rotate(-45deg)",
        ][k];
        b.drawImage(bg, 0, 0, 440, 820);
        b.restore();
      }
      for (let i = 0; i < 120; i++)
        oval(b, rand(0, 440), rand(0, 520), 0.7, 0.7, "#ffffff99");
      if (k === 1) {
        for (let i = 0; i < 30; i++) {
          let x = rand(-12, 430),
            y = rand(235, 470);
          b.fillStyle = "#0a1036";
          b.fillRect(x, y, 35, 550);
          b.fillStyle = i % 2 ? "#00edff" : "#ff55bb";
          b.fillRect(x, y, 2, 500);
          for (let j = 0; j < 28; j++)
            b.fillRect(x + rand(5, 26), y + rand(6, 280), 5, 2);
        }
      }
      if (k === 2 || k === 5) {
        glow(b, 220, 313, 215, k === 5 ? "#ff55ac" : "#59abcd");
        oval(
          b,
          220,
          313,
          95,
          95,
          k === 5
            ? "black"
            : paint(b, 160, 221, 250, 340, "#94ffff", "#6162c1", "#100e48"),
        );
        b.save();
        b.translate(220, 313);
        b.rotate(-0.28);
        b.beginPath();
        b.ellipse(0, 0, 175, 26, 0, 0, pi * 2);
        b.strokeStyle = k === 5 ? "#ffb280" : "#e8b2ff88";
        b.lineWidth = 7;
        b.stroke();
        b.restore();
      }
      b.fillStyle = paint(
        b,
        0,
        0,
        0,
        820,
        "#06091c88",
        "#0b082225",
        "#06082199",
        "#03051aff",
      );
      b.fillRect(0, 0, 440, 820);
    }
    bg.onload = () => {
      scene(theme);
      draw();
    };
    bg.src =
      "data:image/webp;base64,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";
    let mode = "menu",
      theme = 0,
      score = 0,
      combo = 0,
      fire = 0,
      record = 0,
      prev = 0,
      clock = 0,
      held = 0,
      owner = null,
      flight = null,
      fall = 0,
      steps = [],
      camX = 0,
      camY = 0,
      idx = 0,
      landed = -10,
      notice = "",
      toast = 0,
      last = 0,
      muted = false,
      ac,
      particles = [],
      reason = "",
      idle = 0;
    let run = null,
      taps = [],
      seed = 1,
      disposed = false,
      raf,
      busy = false,
      version = 0,
      link = "https://t.me/menkimman1Bot",
      local = !!group;
    function message(s) {
      $("status").textContent = s;
    }
    function lock(flag) {
      busy = flag;
      for (const id of ["go", "extra", "rank"]) $(id).disabled = flag;
    }
    async function request(action, data = {}) {
      const abort = new AbortController(),
        timer = setTimeout(() => abort.abort(), 12000);
      try {
        const res = await fetch("/api/jump", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          signal: abort.signal,
          keepalive: action === "finish" && taps.length < 1800,
          body: JSON.stringify({ auth: initData, group, action, ...data }),
        });
        if (!res.ok) throw Error();
        const result = await res.json();
        if (result.error) throw Error(result.error);
        return result;
      } finally {
        clearTimeout(timer);
      }
    }
    function sync(data) {
      record = data.best;
      link = data.base;
      draw();
    }
    function error(e) {
      message(e.message || "Qayta urinib ko‘ring");
    }
    async function save() {
      if (!run) return;
      const id = run;
      if (!taps.length) {
        run = null;
        return;
      }
      lock(true);
      message("Saqlanmoqda…");
      try {
        const result = await request("finish", { run: id, taps });
        if (disposed || run !== id) return;
        $("go").textContent = "Yana o‘ynash";
        run = null;
        sync(result);
        message("Akkaunt rekordi · " + record);
      } catch (e) {
        if (!disposed) {
          error(e);
          $("go").textContent = "Saqlashni takrorlash";
        }
      } finally {
        lock(false);
      }
    }
    async function board() {
      const id = ++version;
      sheet(
        "board",
        local ? "Guruh reytingi" : "Umumiy reyting",
        "Yuklanmoqda…",
        "Orqaga",
      );
      $("extra").hidden = !group;
      $("extra").textContent = local ? "Umumiy reyting" : "Guruh reytingi";
      try {
        const data = await request("board", { local });
        if (disposed || id !== version) return;
        sync(data);
        $("desc").textContent = "Sizning rekordingiz · " + data.own;
        $("ranks").hidden = false;
        $("ranks").textContent =
          data.top
            .map(([name, n], i) => i + 1 + ". " + name + " — " + n)
            .join("\n") || "Hali rekord yo‘q";
      } catch (e) {
        if (version === id) error(e);
      }
    }
    $("rank").onclick = board;
    $("teamPlay").onclick = () => {
      const dest = link + "?startgroup=drive";
      if (tg?.openTelegramLink) tg.openTelegramLink(dest);
      else window.open(dest, "_blank", "noopener");
    };
    $("invite").onclick = () => {
      const url = link + "?startapp=" + (group ? "njg_" + group : "nj");
      const dest =
        "https://t.me/share/url?url=" +
        encodeURIComponent(url) +
        "&text=" +
        encodeURIComponent("Neon Jump · Rekordimni yangilay olasizmi?");
      if (tg?.openTelegramLink) tg.openTelegramLink(dest);
      else window.open(dest, "_blank", "noopener");
    };
    function tone(f, d = 0.13) {
      if (muted || !ac || !settings.sound || settings.quiet) return;
      let o = ac.createOscillator(),
        v = ac.createGain();
      o.frequency.value = f;
      v.gain.setValueAtTime(
        (0.08 * (settings.volume ?? 50)) / 70,
        ac.currentTime,
      );
      v.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + d);
      o.connect(v);
      v.connect(ac.destination);
      o.start();
      o.stop(ac.currentTime + d);
    }
    function unlock() {
      try {
        ac ??= new AudioContext();
        ac.resume().catch(() => {});
      } catch {}
    }
    function add() {
      const j = steps.length,
        p = steps[j - 1];
      let state = (seed + 7919 * j) % 2147483647;
      const rand = (a, z) =>
        a + (z - a) * ((state = (state * 48271) % 2147483647) / 2147483647);
      const gap = j === 1 ? 185 : rand(152, 219),
        type =
          j < 2
            ? 0
            : j === 2
              ? 1
              : j === 3
                ? 6
                : j < 6
                  ? 0
                  : rand(0, 1) < 0.34
                    ? 0
                    : Math.floor(rand(1, 7));
      steps.push({
        x: p ? p.x + gap : 0,
        y: 0,
        type,
        r: Math.max(34, 54 - j * 0.46),
        phase: rand(0, 6),
        shift: 0,
        landingX: 0,
      });
    }
    function restingX() {
      const p = steps[idx],
        a = clamp((clock - landed) / 0.48);
      return (
        pos(idx, clock) +
        p.landingX +
        (p.type === 3
          ? Math.min(11, p.r * 0.95 - p.landingX) * (1 - (1 - a) ** 2)
          : 0)
      );
    }
    function pos(j, t) {
      const p = steps[j];
      return (
        p.x +
        (j <= idx ? p.shift : p.type === 4 ? Math.sin(3 * t + p.phase) * 21 : 0)
      );
    }
    function reset() {
      idx = score = combo = clock = held = fire = fall = toast = theme = 0;
      prev = record;
      owner = flight = null;
      particles = [];
      steps = [];
      landed = -10;
      for (let i = 0; i < 6; i++) add();
      camX = 115;
      camY = 0;
      scene(0);
      draw();
    }
    function sheet(m, h, d, cta) {
      message("");
      $("ranks").hidden = true;
      $("teamPlay").hidden = $("buttons").hidden =
        m === "pause" || m === "board";
      mode = m;
      owner = null;
      held = 0;
      $("panel").hidden = false;
      $("title").textContent = h;
      $("desc").textContent = d;
      $("go").textContent = cta;
      $("extra").hidden = m === "menu";
      $("extra").textContent =
        m === "pause" ? "O‘yinni tugatish" : "Bosh menyu";
      $("pause").hidden = true;
    }
    function menu() {
      const id = ++version;
      reset();
      request("info")
        .then((d) => {
          if (!disposed && version === id) sync(d);
        })
        .catch((e) => {
          if (version === id) error(e);
        });
      sheet(
        "menu",
        "Sakrash kuchini tanlang",
        "Bosib turing. Koptok siqilgach, qo‘yib yuboring. Keyingi sakrash qo‘ngan joyingizdan boshlanadi.",
        "O‘ynash",
      );
    }
    async function play(resume = false) {
      if (busy) return;
      unlock();
      ++version;
      if (!resume) {
        if (run) {
          await save();
          if (run) return;
        }
        lock(true);
        message("Tayyorlanmoqda…");
        try {
          const data = await request("start");
          if (disposed) return;
          sync(data);
          seed = data.seed;
          run = data.run;
          taps = [];
          reset();
        } catch (e) {
          error(e);
          return;
        } finally {
          lock(false);
        }
      }
      mode = "play";
      $("panel").hidden = true;
      $("pause").hidden = false;
      last = Math.ceil(performance.now());
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(frame);
      tone(510);
    }
    function pause() {
      if (mode === "play")
        sheet(
          "pause",
          "Pauza",
          score + " ball · " + idx + " ta ustun",
          "Davom etish",
        );
    }
    $("go").onclick = () =>
      mode === "board"
        ? menu()
        : mode === "end" && run
          ? save()
          : play(mode === "pause");
    $("extra").onclick = () => {
      if (mode === "board") {
        local = !local;
        board();
        return;
      }
      if (mode === "pause") {
        sheet("end", score + " ball", idx + " ta ustun", "Yana o‘ynash");
        save();
      } else if (run) {
        run = null;
        menu();
      } else menu();
    };
    $("pause").onclick = pause;
    $("sound").onclick = () => {
      muted = !muted;
      $("sound").textContent = muted ? "×" : "♫";
      if (!muted) {
        unlock();
        tone(660);
      }
    };
    window.onblur = pause;
    const hide = () => {
      if (parentDoc.hidden) pause();
    };
    parentDoc.addEventListener("visibilitychange", hide);
    function hold(id) {
      if (mode === "play" && !flight && !fall && owner === null) {
        owner = id;
        held = 0;
      }
    }
    function power() {
      return Math.min(1, held / (steps[idx].type === 5 ? 0.79 : 1.04));
    }
    function jump(id) {
      if (id !== owner || mode !== "play") return;
      const p = steps[idx],
        q = steps[idx + 1],
        a = restingX(),
        z = pos(idx + 1, clock + 0.52),
        dx = z - a,
        dy = q.y - p.y,
        dist = Math.hypot(dx, dy),
        len = 70 + 235 * power() + (p.type === 5 ? 16 : 0);
      flight = {
        release: Math.round(clock * 1000),
        held: Math.round(held * 1000),
        x: a,
        y: p.y,
        dx: (dx * len) / dist,
        dy: (dy * len) / dist,
        err: len - dist,
        tx: z,
        start: clock,
        high: 77 + power() * 61,
      };
      owner = null;
      held = 0;
      tone(370 + len, 0.16);
    }
    c.onpointerdown = (e) => {
      if (e.isPrimary && e.button === 0) {
        e.preventDefault();
        c.setPointerCapture(e.pointerId);
        hold(e.pointerId);
      }
    };
    c.onpointerup = (e) => jump(e.pointerId);
    c.onlostpointercapture = c.onpointercancel = (e) => {
      if (owner === e.pointerId) {
        owner = null;
        held = 0;
      }
    };
    c.oncontextmenu = (e) => e.preventDefault();
    window.onkeydown = (e) => {
      if (e.code === "Space") {
        e.preventDefault();
        if (!e.repeat) hold("key");
      }
      if (e.code === "Escape") pause();
    };
    window.onkeyup = (e) => {
      if (e.code === "Space") {
        e.preventDefault();
        jump("key");
      }
    };
    function fail(msg) {
      fall = 0.001;
      reason = msg;
      owner = null;
      held = 0;
      tone(105, 0.38);
    }
    function arrive() {
      const q = steps[idx + 1],
        e = flight.err,
        limit = q.r * 0.95;
      if (Math.abs(e) > limit) {
        fail(e > 0 ? "Kuch ortiqcha bo‘ldi" : "Biroz uzoqroq sakrang");
        return;
      }
      taps.push([flight.release, flight.held, Math.round(clock * 1000)]);
      q.landingX = flight.x + flight.dx - flight.tx;
      q.landingY = flight.y + flight.dy - q.y;
      q.shift = flight.tx - q.x;
      idx++;
      landed = clock;
      add();
      const perfect = Math.abs(e) < limit * 0.23;
      combo = perfect ? combo + 1 : 0;
      if (combo && combo % 10 === 0) fire = clock + 5;
      let pts =
        (combo === 3 ? 5 : combo === 5 ? 10 : perfect ? 2 : 1) *
          (q.type === 1 ? 2 : 1) +
        (q.type === 6 ? 3 : 0);
      if (fire - clock > 0.0001) pts *= 2;
      score += pts;
      notice =
        (perfect
          ? "PERFECT"
          : Math.abs(e) > 0.8 * limit
            ? "Sal qoldi!"
            : "Ajoyib!") +
        "  +" +
        pts;
      toast = 0.86;
      if (score > record) {
        record = score;
      }
      const k = limits.filter((v) => v <= score).length - 1;
      if (k !== theme) {
        theme = k;
        scene(k);
      }
      tone(430 + Math.min(10, combo) * 59, 0.23);
      for (let j = 0; j < 18; j++)
        particles.push({
          x: flight.x + flight.dx,
          y: q.y,
          dx: rand(-104, 104),
          dy: rand(-172, -36),
          life: 0.54,
          col: perfect ? "#ffe683" : "#6bf8fe",
        });
      flight = null;
    }
    function update(dt) {
      clock = Math.round((clock + dt) * 1000) / 1000;
      toast -= dt;
      if (fall) {
        fall += dt;
        if (fall > 0.53) {
          sheet(
            "end",
            score +
              " ball · " +
              (score > prev ? "Yangi rekord!" : idx + " ta ustun"),
            reason,
            "Yana o‘ynash",
          );
          save();
        }
        return;
      }
      if (owner !== null) held = Math.round((held + dt) * 1000) / 1000;
      if (flight && Math.round((clock - flight.start) * 1000) >= 520) arrive();
      if (
        !flight &&
        steps[idx].type === 2 &&
        Math.round((clock - landed) * 1000) > 2000
      )
        fail("Ustun qulab tushdi");
      const mix = 1 - Math.exp(-dt * 8);
      camX += (pos(idx, clock) + 115 - camX) * mix;
      camY += (steps[idx].y - camY) * mix;
      particles = particles.filter((p) => {
        p.life -= dt;
        p.x += p.dx * dt;
        p.y += p.dy * dt;
        p.dy += 440 * dt;
        return p.life > 0;
      });
    }
    function pillar(j) {
      const q = steps[j],
        x = 220 + pos(j, clock) - camX,
        y = 495 + q.y - camY + (fall && !flight && j === idx ? fall * 700 : 0),
        r = q.r,
        col = j === idx + 1 && !q.type ? "#ffac45" : colors[q.type];
      if (x < -70 || x > 510 || y < 162 || y > 880) return;
      g.save();
      g.translate(x, y);
      g.globalAlpha = j < idx ? 0.34 : j > idx + 1 ? 0.52 : 1;
      const h = r * 0.43,
        metal = paint(
          g,
          -r,
          0,
          r,
          0,
          "#0a0c27",
          "#313959",
          "#161938",
          "#050818",
          "#18213e",
        );
      g.fillStyle = metal;
      g.fillRect(-r, 0, r * 2, 720);
      g.fillStyle = paint(g, 0, h, 0, h + 212, col + "bb", col + "00");
      for (let n = -4; n <= 4; n++)
        g.fillRect(
          n * r * 0.215,
          h * Math.sqrt(1 - (n * 0.215) ** 2),
          n % 2 ? 1 : 2,
          240,
        );
      E(0, 15, r, h, col);
      E(0, 12, r, h, metal);
      E(0, 5, r, h, "#05081d");
      glow(g, 0, 0, r * 1.52, col + "77");
      E(0, 0, r, h, col);
      E(0, -2, r - 2, h - 1, "#faffff");
      E(0, -2, r - 4, h - 3, paint(g, -r, 0, r, 0, col, "#101634", col));
      E(0, -2, r * 0.37, h * 0.37, col);
      E(0, -2, r * 0.32, h * 0.3, "#17203a");
      E(0, -2, 6, 2.6, "white");
      if (j === idx + 1) {
        if (q.type) text(names[q.type], 0, -h - 16, 15, col);
        else text("⌄", 0, -h - 12, 26, "#fff");
        if (prev && score <= prev && score + 2 >= prev)
          text("👑", 0, -h - 47, 22);
      }
      if (j === idx && q.type === 2)
        text(Math.max(0, 2 - clock + landed).toFixed(1) + " s", 0, 64, 19, col);
      if (j === idx && q.type === 5) text("⚡", 0, 66, 20);
      g.restore();
    }
    function sphere() {
      let x = restingX(),
        y = steps[idx].y,
        z = 0;
      const f = flight,
        t = f ? clamp((clock - f.start) / 0.52) : 0,
        a = clock - landed;
      if (f) {
        x = f.x + f.dx * t;
        y = f.y + f.dy * t;
        z = 4 * f.high * t * (1 - t);
      } else if (a < 0.29) z = 9 * Math.sin((pi * a) / 0.29);
      x += 220 - camX;
      y += 495 - camY + fall * fall * 1190;
      const p = power(),
        hot = fire - clock > 0.0001,
        col = hot ? "#ff7028" : "#39ffe1",
        r = 25;
      E(x, y, 23 - z * 0.1, 8, "#0106179a");
      if (f)
        for (let j = 1; j < 13; j++) {
          const u = t - j * 0.016;
          if (u < 0) break;
          E(
            x - f.dx * (t - u),
            y - 25 - f.dy * (t - u) - 4 * f.high * u * (1 - u),
            16 - j,
            16 - j,
            hot ? "#ff9a39ac" : "#85ffe450",
          );
        }
      g.save();
      g.translate(x, y - z);
      g.scale(1 + p * 0.35, 1 - p * 0.57);
      g.translate(0, -r);
      glow(g, 0, 0, 44 + p * 37, col + "bf");
      const b = g.createRadialGradient(-9, -11, 1, 0, 0, 25);
      b.addColorStop(0, "white");
      b.addColorStop(0.32, hot ? "#fff765" : "#77fff3");
      b.addColorStop(0.77, hot ? "#ed3400" : "#009f96");
      b.addColorStop(1, col);
      E(0, 0, r, r, "white");
      E(0, 0, r - 1, r - 1, b);
      E(-8, -10, 6, 4, "#ffffffce");
      if (p) E(0, 0, 24, 24, "rgba(255,255,255," + p * 0.66 + ")");
      g.restore();
    }
    function draw() {
      g.drawImage(sky, 0, 0);
      for (let j = idx + 3; j >= Math.max(0, idx - 1); j--) pillar(j);
      sphere();
      for (let p of particles)
        E(
          220 + p.x - camX,
          495 + p.y - camY,
          3 * p.life + 1,
          3 * p.life + 1,
          p.col,
        );
      text("N E O N   J U M P", 220, 46, 16, "#75ffe7");
      text(score, 220, 116, 64);
      text("Rekord  " + record, 220, 149, 17, "#b9fcff");
      if (mode !== "play") return;
      if (toast > 0) text(notice, 220, 217 + toast * 18, 24, "#fff1a6");
      g.fillStyle = paint(g, 0, 615, 0, 820, "#06061b00", "#050720");
      g.fillRect(0, 615, 440, 205);
      text(
        fire - clock > 0.0001
          ? "FIRE MODE  ×2  ·  " + Math.ceil(fire - clock) + " s"
          : combo > 1
            ? "COMBO ×" + combo
            : themes[theme].toUpperCase(),
        220,
        696,
        18,
        fire - clock > 0.0001 ? "#ffae51" : "#75ffe7",
      );
      if (!flight && !fall)
        text(
          owner !== null
            ? "Qo‘yib yuboring"
            : idx < 3
              ? "Sakrash uchun bosib turing"
              : "",
          220,
          749,
          18,
        );
      if (fall) text(reason, 220, 749, 19, "#ffadbd");
    }
    let lag = 0;
    function frame(now) {
      if (disposed || mode !== "play") return;
      if (!lite) {
        lag = Math.max(0,lag + (now-last > 36 ? 2 : -1));
        if (lag >= 12) { lite = true; resolution(1.25); }
      }
      let dt = clamp((Math.floor(now) - Math.floor(last)) / 1000, 0, 0.06);
      last = now;
      if (mode === "play") {
        update(dt);
        draw();
      }
      raf = requestAnimationFrame(frame);
    }
    menu();
    draw();

    return () => {
      disposed = true;
      cancelAnimationFrame(raf);
      parentDoc.removeEventListener("visibilitychange", hide);
      if (run && taps.length && !busy) save();
      ac?.close().catch(() => {});
      bg.onload = null;
    };
  }
})();
