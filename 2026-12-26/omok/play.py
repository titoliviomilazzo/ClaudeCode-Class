"""오목(Gomoku) 대국 결과 시각화 실행기.

grader.py의 대국 로그를 HTML5 바둑판 게임 그래픽으로 재생합니다.
통과한 단계(승리)를 순서대로 재생한 뒤 첫 패배 단계에서 정지합니다.
"""

from __future__ import annotations

import json
import os
import tempfile
import webbrowser

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <title>Omok AI Grader Visualizer</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 20px;
      background: #0f1117;
      color: #f1f5f9;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    .card {
      background: #181a20;
      border: 1px solid #2e3340;
      border-radius: 14px;
      padding: 18px 20px;
      max-width: 680px;
      margin: 0 auto;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 12px;
    }
    .title { font-size: 16px; font-weight: 700; }
    .score {
      font-size: 13px;
      font-weight: 700;
      padding: 4px 12px;
      border-radius: 999px;
      background: rgba(59, 130, 246, 0.18);
      color: #60a5fa;
      border: 1px solid rgba(96, 165, 250, 0.35);
    }
    .tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
    button {
      cursor: pointer;
      font-family: inherit;
      border-radius: 8px;
      border: 1px solid #334155;
      background: #262a34;
      color: #e2e8f0;
      padding: 6px 12px;
      font-size: 12px;
      font-weight: 600;
      transition: transform 0.08s ease, opacity 0.15s ease;
    }
    button:hover:not(:disabled) { opacity: 0.9; }
    button:active:not(:disabled) { transform: scale(0.96); }
    button:disabled { opacity: 0.4; cursor: default; }
    button.active { background: #3b82f6; color: #ffffff; border-color: #3b82f6; }
    .tab-pass { border-color: rgba(52, 211, 153, 0.45); }
    .tab-fail { border-color: rgba(248, 113, 113, 0.45); }
    .meta {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 10px;
      font-size: 13px;
      color: #94a3b8;
    }
    .badge {
      font-size: 11px;
      font-weight: 700;
      padding: 3px 10px;
      border-radius: 999px;
    }
    .badge.pass { background: rgba(16, 185, 129, 0.18); color: #34d399; border: 1px solid rgba(52, 211, 153, 0.35); }
    .badge.win { background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(251, 191, 36, 0.45); }
    .badge.fail { background: rgba(239, 68, 68, 0.18); color: #f87171; border: 1px solid rgba(248, 113, 113, 0.35); }
    .stage-wrap {
      background: #14161c;
      border: 1px solid #334155;
      border-radius: 10px;
      padding: 12px;
      display: flex;
      justify-content: center;
      align-items: center;
    }
    canvas { display: block; border-radius: 6px; box-shadow: 0 6px 20px rgba(0, 0, 0, 0.45); }
    .controls {
      margin-top: 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
    }
    .btn-group { display: flex; gap: 6px; flex-wrap: wrap; }
    .hint { font-size: 12px; color: #94a3b8; }
  </style>
</head>
<body>
  <div class="card">
    <div class="header">
      <div class="title">오목 (Gomoku) AI 대국 리플레이</div>
      <div id="total-score" class="score"></div>
    </div>

    <div class="tabs" id="tabs"></div>

    <div class="meta">
      <span id="level-name"></span>
      <div style="display:flex; align-items:center; gap:8px;">
        <span id="step-label"></span>
        <span id="status-badge" class="badge"></span>
      </div>
    </div>

    <div class="stage-wrap">
      <canvas id="boardCanvas" width="380" height="380"></canvas>
    </div>

    <div class="controls">
      <div class="btn-group">
        <button id="btn-reset" onclick="resetMatch()">⏮ 처음</button>
        <button id="btn-prev" onclick="stepPrev()">◀ 이전</button>
        <button id="btn-play" class="active" onclick="togglePlay()">▶ 자동 재생</button>
        <button id="btn-next" onclick="stepNext()">다음 ▶</button>
      </div>
      <span class="hint">흑(●): 내 AI · 백(○): 상대 봇</span>
    </div>
  </div>

  <script>
    const DATA = __DATA_JSON__;
    const MATCHES = DATA.matches;
    const N = DATA.board_size;

    let currentIdx = 0;
    let currentStep = 0;
    let isPlaying = false;
    let playTimer = null;

    const canvas = document.getElementById("boardCanvas");
    const ctx = canvas.getContext("2d");

    document.getElementById("total-score").textContent =
      "현재 점수: " + DATA.score + " / 100점 (" + DATA.passed + "/" + MATCHES.length + " 승리)";

    (function initTabs() {
      const tabsEl = document.getElementById("tabs");
      MATCHES.forEach(function (m, idx) {
        const btn = document.createElement("button");
        btn.id = "tab-" + idx;
        btn.textContent = (m.passed ? "✓ " : "✗ ") + "Lv." + m.id;
        btn.onclick = function () { selectMatch(idx); };
        tabsEl.appendChild(btn);
      });
    })();

    function selectMatch(idx) {
      stopPlay();
      currentIdx = idx;
      currentStep = 0;
      updateUI();
      drawBoard();
      isPlaying = true;
      updatePlayButton();
      scheduleNextTick(300);
    }

    function scheduleNextTick(delay) {
      clearTimeout(playTimer);
      if (!isPlaying) return;
      const m = MATCHES[currentIdx];
      playTimer = setTimeout(function () {
        if (!isPlaying) return;
        if (currentStep < m.moves.length) {
          currentStep++;
          updateUI();
          drawBoard();
          scheduleNextTick(170);
        } else {
          // If this match was a win and there is a next match, advance to it (stops after showing first loss)
          const nextIdx = currentIdx + 1;
          if (m.passed && nextIdx < MATCHES.length) {
            playTimer = setTimeout(function () {
              if (isPlaying) selectMatch(nextIdx);
            }, 900);
          } else {
            isPlaying = false;
            updatePlayButton();
          }
        }
      }, delay);
    }

    function stopPlay() {
      isPlaying = false;
      clearTimeout(playTimer);
      updatePlayButton();
    }

    function togglePlay() {
      const m = MATCHES[currentIdx];
      if (isPlaying) {
        stopPlay();
      } else {
        if (currentStep >= m.moves.length) {
          currentStep = 0;
          updateUI();
          drawBoard();
        }
        isPlaying = true;
        updatePlayButton();
        scheduleNextTick(120);
      }
    }

    function resetMatch() {
      stopPlay();
      currentStep = 0;
      updateUI();
      drawBoard();
    }

    function stepPrev() {
      stopPlay();
      if (currentStep > 0) {
        currentStep--;
        updateUI();
        drawBoard();
      }
    }

    function stepNext() {
      stopPlay();
      const m = MATCHES[currentIdx];
      if (currentStep < m.moves.length) {
        currentStep++;
        updateUI();
        drawBoard();
      }
    }

    function updatePlayButton() {
      const btn = document.getElementById("btn-play");
      const m = MATCHES[currentIdx];
      btn.textContent = isPlaying
        ? "⏸ 일시정지"
        : (currentStep >= m.moves.length ? "↻ 다시 재생" : "▶ 자동 재생");
    }

    function updateUI() {
      for (let idx = 0; idx < MATCHES.length; idx++) {
        const cls = (idx === currentIdx ? "active " : "") + (MATCHES[idx].passed ? "tab-pass" : "tab-fail");
        document.getElementById("tab-" + idx).className = cls;
      }

      const m = MATCHES[currentIdx];
      const total = m.moves.length;
      document.getElementById("level-name").textContent = m.name + " — " + m.message;
      document.getElementById("step-label").textContent = "수순 " + currentStep + " / " + total;

      const badge = document.getElementById("status-badge");
      if (currentStep === total) {
        if (m.passed) {
          badge.textContent = "★ WIN!";
          badge.className = "badge win";
        } else {
          badge.textContent = "✗ LOSE";
          badge.className = "badge fail";
        }
      } else {
        badge.textContent = m.passed ? "WIN" : "LOSE";
        badge.className = "badge " + (m.passed ? "pass" : "fail");
      }

      document.getElementById("btn-prev").disabled = currentStep === 0;
      document.getElementById("btn-next").disabled = currentStep === total;
      updatePlayButton();
    }

    function drawBoard() {
      const size = canvas.width;
      const pad = 24;
      const cell = (size - pad * 2) / (N - 1);

      // Wooden board background
      const grad = ctx.createLinearGradient(0, 0, size, size);
      grad.addColorStop(0, "#dfac6c");
      grad.addColorStop(1, "#c88e4b");
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, size, size);

      // Grid lines
      ctx.strokeStyle = "#4a3319";
      ctx.lineWidth = 1.2;
      for (let i = 0; i < N; i++) {
        const p = pad + i * cell;
        ctx.beginPath();
        ctx.moveTo(pad, p);
        ctx.lineTo(size - pad, p);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(p, pad);
        ctx.lineTo(p, size - pad);
        ctx.stroke();
      }

      // Star points (화점) for 11x11
      const stars = [[2, 2], [2, 8], [5, 5], [8, 2], [8, 8]];
      ctx.fillStyle = "#4a3319";
      stars.forEach(function (pt) {
        ctx.beginPath();
        ctx.arc(pad + pt[1] * cell, pad + pt[0] * cell, 3.2, 0, Math.PI * 2);
        ctx.fill();
      });

      const m = MATCHES[currentIdx];
      const stoneR = cell * 0.43;

      for (let i = 0; i < currentStep; i++) {
        const mv = m.moves[i];
        const x = pad + mv.c * cell;
        const y = pad + mv.r * cell;

        // Shadow
        ctx.fillStyle = "rgba(0,0,0,0.32)";
        ctx.beginPath();
        ctx.arc(x + 1.5, y + 2, stoneR, 0, Math.PI * 2);
        ctx.fill();

        // Stone
        const sg = ctx.createRadialGradient(x - stoneR * 0.3, y - stoneR * 0.3, stoneR * 0.1, x, y, stoneR);
        if (mv.stone === 1) {
          sg.addColorStop(0, "#4b5563");
          sg.addColorStop(1, "#111827");
        } else {
          sg.addColorStop(0, "#ffffff");
          sg.addColorStop(1, "#cbd5e1");
        }
        ctx.fillStyle = sg;
        ctx.beginPath();
        ctx.arc(x, y, stoneR, 0, Math.PI * 2);
        ctx.fill();

        // Move number
        ctx.fillStyle = mv.stone === 1 ? "rgba(255,255,255,0.75)" : "rgba(15,23,42,0.75)";
        ctx.font = "bold " + Math.max(9, Math.round(cell * 0.32)) + "px sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(String(i + 1), x, y + 0.5);

        // Last move ring
        if (i === currentStep - 1) {
          ctx.strokeStyle = "#ef4444";
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.arc(x, y, stoneR * 0.65, 0, Math.PI * 2);
          ctx.stroke();
        }
      }

      // Highlight winning 5-in-a-row at final step
      if (currentStep === m.moves.length && m.win_line && m.win_line.length === 5) {
        const first = m.win_line[0];
        const last = m.win_line[4];
        ctx.strokeStyle = m.passed ? "#fbbf24" : "#ef4444";
        ctx.lineWidth = 4;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(pad + first[1] * cell, pad + first[0] * cell);
        ctx.lineTo(pad + last[1] * cell, pad + last[0] * cell);
        ctx.stroke();
      }
    }

    selectMatch(0);
  </script>
</body>
</html>
"""


def launch_visualizer(matches: list[dict], score: int, passed: int, board_size: int) -> str:
    payload = {
        "score": score,
        "passed": passed,
        "board_size": board_size,
        "matches": matches,
    }
    html = HTML_TEMPLATE.replace("__DATA_JSON__", json.dumps(payload, ensure_ascii=False))
    out_path = os.path.join(tempfile.gettempdir(), "omok_play_preview.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    webbrowser.open(f"file:///{out_path.replace(os.sep, '/')}")
    return out_path
