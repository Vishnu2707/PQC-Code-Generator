/* ==============================================
   NOOB.EXE · PQC SNAKE (Nokia 3310 + PQC Arcade)
   ============================================== */

function stopPqcSnake() {
  if (window.__pqcSnakeLoop) cancelAnimationFrame(window.__pqcSnakeLoop);
  if (window.__pqcSnakeTimer) clearInterval(window.__pqcSnakeTimer);

  if (window.__pqcKeyDown) {
    window.removeEventListener("keydown", window.__pqcKeyDown);
    window.__pqcKeyDown = null;
  }
  if (window.__pqcKeyUp) {
    window.removeEventListener("keyup", window.__pqcKeyUp);
    window.__pqcKeyUp = null;
  }
  if (window.__pqcTouchStart) {
    window.__pqcTouchTarget.removeEventListener(
      "touchstart",
      window.__pqcTouchStart
    );
    window.__pqcTouchStart = null;
  }
  if (window.__pqcTouchEnd) {
    window.__pqcTouchTarget.removeEventListener(
      "touchend",
      window.__pqcTouchEnd
    );
    window.__pqcTouchEnd = null;
  }
}

// Open/close wiring
document.addEventListener("DOMContentLoaded", () => {
  const overlay = document.getElementById("noobGameOverlay");
  const triggers = document.querySelectorAll("[data-noob-mode]");
  const closeBtn = document.getElementById("noobCloseBtn");

  if (!overlay || !closeBtn) return;

  let opener;
  function closeGame() {
    overlay.classList.add("hidden");
    stopPqcSnake();
    opener?.focus();
  }

  for (const trigger of triggers) {
    trigger.addEventListener("click", () => {
      opener = trigger;
      overlay.classList.remove("hidden");
      startPqcSnake(closeGame);
      closeBtn.focus();
    });
  }

  closeBtn.addEventListener("click", closeGame);
  overlay.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      event.preventDefault();
      closeGame();
    }
    if (event.key === "Tab") {
      const controls = [...overlay.querySelectorAll("button")].filter(
        (button) => !button.disabled && button.getClientRects().length,
      );
      const first = controls[0];
      const last = controls.at(-1);
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
  });
});

/* ==============================================
   MAIN GAME LOGIC
   ============================================== */
function startPqcSnake(closeGame) {
  stopPqcSnake(); // reset any previous game

  const overlay = document.getElementById("noobGameOverlay");
  const canvas = document.getElementById("noobGameCanvas");
  if (!canvas) return;

  const ctx = canvas.getContext("2d");
  const W = canvas.width;
  const H = canvas.height;

  // Nokia LCD palette but softened to fit site
  const LCD_BG = "#dfe8c9";
  const LCD_DARK = "#1f2933";
  const LCD_GRID = "rgba(31,41,51,0.18)";
  const LCD_BORDER = "#2b2b2b";
  const LCD_TEXT_DIM = "#4b5563";

  // Grid
  const COLS = 30;
  const ROWS = 20;
  const CELL = Math.min(Math.floor(W / COLS), Math.floor(H / ROWS));
  const boardW = COLS * CELL;
  const boardH = ROWS * CELL;
  const offsetX = Math.floor((W - boardW) / 2);
  const offsetY = Math.floor((H - boardH) / 2);

  // UI elements
  const conceptTitle = document.getElementById("conceptTitle");
  const conceptDesc = document.getElementById("conceptDesc");
  const xpFill = document.getElementById("xpFill");
  const xpLabel = document.getElementById("xpLabel");
  const card = document.getElementById("conceptCard");
  const cardTitle = document.getElementById("cardTitle");
  const cardBody = document.getElementById("cardBody");
  const backBtn = document.getElementById("backToArcadeBtn");
  const finalCard = document.getElementById("finalCard");
  const finalPlayAgainBtn = document.getElementById("finalPlayAgainBtn");
  const finalBackBtn = document.getElementById("finalBackBtn");

  // PQC roadmap nodes
  const roadmap = [
    {
      label: "Why PQC now?",
      desc: "Encrypted traffic collected today may still be sensitive when powerful quantum computers become available.",
    },
    {
      label: "What is cryptography?",
      desc: "Cryptography helps keep messages private, detect tampering, and authenticate software and connections.",
    },
    {
      label: "Quantum threat",
      desc: "Large quantum computers running Shor’s algorithm can break RSA/ECC, exposing encrypted data collected today.",
    },
    {
      label: "Post-Quantum Cryptography",
      desc: "New algorithms built on lattices, codes and hashes, designed to resist both classical and quantum attacks.",
    },
    {
      label: "ML-KEM (formerly Kyber)",
      desc: "NIST’s key encapsulation standard. TLS can combine ML-KEM with classical X25519 for hybrid key establishment.",
    },
    {
      label: "ML-DSA",
      desc: "PQC signature scheme for signing software, firmware and certificates in a quantum-safe way.",
    },
    {
      label: "Falcon",
      desc: "An experimental signature option with compact signatures. Check formats and interoperability before use.",
    },
    {
      label: "PQC migration & careers",
      desc: "Start with a cryptographic inventory. Test hybrid TLS and signing changes before deployment.",
    },
  ];

  let currentNodeIndex = 0;
  let unlockedCount = 0;

  // Snake state
  let snake = [
    { x: Math.floor(COLS / 2), y: Math.floor(ROWS / 2) },
    { x: Math.floor(COLS / 2) - 1, y: Math.floor(ROWS / 2) },
    { x: Math.floor(COLS / 2) - 2, y: Math.floor(ROWS / 2) },
  ];
  let dir = { x: 1, y: 0 };
  let nextDir = { x: 1, y: 0 };
  let food = null;

  let running = false;
  let pausedForCard = false;
  let gameOver = false;

  // Touch swipe state
  let touchStartX = null;
  let touchStartY = null;

  function spawnFood() {
    if (currentNodeIndex >= roadmap.length) {
      food = null;
      return;
    }
    while (true) {
      const fx = Math.floor(Math.random() * COLS);
      const fy = Math.floor(Math.random() * ROWS);
      if (!snake.some((s) => s.x === fx && s.y === fy)) {
        food = { x: fx, y: fy };
        break;
      }
    }
  }

  function updateXP() {
    xpFill.style.width = `${(unlockedCount / roadmap.length) * 100}%`;
    xpLabel.textContent = `${unlockedCount} / ${roadmap.length} unlocked`;
  }

  function showCard(node) {
    pausedForCard = true;
    cardTitle.textContent = node.label;
    cardBody.textContent = node.desc;
    card.classList.remove("hidden");
  }

  function hideCard() {
    pausedForCard = false;
    card.classList.add("hidden");
  }

  function showFinalCard() {
    running = false;
    pausedForCard = false;
    finalCard.classList.remove("hidden");
  }

  function hideFinalCard() {
    finalCard.classList.add("hidden");
  }

  function resetSnake() {
    snake = [
      { x: Math.floor(COLS / 2), y: Math.floor(ROWS / 2) },
      { x: Math.floor(COLS / 2) - 1, y: Math.floor(ROWS / 2) },
      { x: Math.floor(COLS / 2) - 2, y: Math.floor(ROWS / 2) },
    ];
    dir = { x: 1, y: 0 };
    nextDir = { x: 1, y: 0 };
    running = false;
    gameOver = false;
    spawnFood();
  }

  // Initial text
  conceptTitle.textContent = "PQC Snake · 3310 Mode";
  conceptDesc.textContent =
    "Classic Snake on a Nokia-style LCD. Each node you eat unlocks another step in the PQC roadmap from motivation → engineer.";
  updateXP();
  resetSnake();

  if (backBtn) {
    backBtn.onclick = () => {
      closeGame();
    };
  }

  if (finalPlayAgainBtn) {
    finalPlayAgainBtn.onclick = () => {
      // restart snake but keep roadmap completed
      hideFinalCard();
      resetSnake();
      running = true;
    };
  }

  if (finalBackBtn) {
    finalBackBtn.onclick = () => {
      hideFinalCard();
      closeGame();
    };
  }

  function wrap(v, max) {
    if (v < 0) return max - 1;
    if (v >= max) return 0;
    return v;
  }

  // Keyboard input
  function onKeyDown(e) {
    if (overlay.classList.contains("hidden")) return;

    if (e.code === "Space") {
      e.preventDefault();
      if (pausedForCard) {
        hideCard();
        running = true;
        return;
      }
      if (gameOver) {
        resetSnake();
        return;
      }
      running = !running;
      return;
    }

    if (pausedForCard && e.code === "Enter") {
      e.preventDefault();
      hideCard();
      running = true;
      return;
    }

    if (e.code === "ArrowUp" && dir.y !== 1) {
      nextDir = { x: 0, y: -1 };
    } else if (e.code === "ArrowDown" && dir.y !== -1) {
      nextDir = { x: 0, y: 1 };
    } else if (e.code === "ArrowLeft" && dir.x !== 1) {
      nextDir = { x: -1, y: 0 };
    } else if (e.code === "ArrowRight" && dir.x !== -1) {
      nextDir = { x: 1, y: 0 };
    }
  }

  function onKeyUp(_e) {
    // no-op
  }

  window.addEventListener("keydown", onKeyDown);
  window.addEventListener("keyup", onKeyUp);
  window.__pqcKeyDown = onKeyDown;
  window.__pqcKeyUp = onKeyUp;

  // Touch swipe controls (mobile)
  function onTouchStart(e) {
    if (overlay.classList.contains("hidden")) return;
    if (e.touches.length > 1) return;
    const t = e.touches[0];
    touchStartX = t.clientX;
    touchStartY = t.clientY;
  }

  function onTouchEnd(e) {
    if (overlay.classList.contains("hidden")) return;
    if (touchStartX === null || touchStartY === null) return;

    const t = e.changedTouches[0];
    const dx = t.clientX - touchStartX;
    const dy = t.clientY - touchStartY;
    const absX = Math.abs(dx);
    const absY = Math.abs(dy);
    const threshold = 25; // min pixels

    if (absX < threshold && absY < threshold) {
      touchStartX = touchStartY = null;
      return;
    }

    e.preventDefault();

    if (absX > absY) {
      // horizontal swipe
      if (dx > 0 && dir.x !== -1) {
        nextDir = { x: 1, y: 0 };
      } else if (dx < 0 && dir.x !== 1) {
        nextDir = { x: -1, y: 0 };
      }
    } else {
      // vertical swipe
      if (dy > 0 && dir.y !== -1) {
        nextDir = { x: 0, y: 1 };
      } else if (dy < 0 && dir.y !== 1) {
        nextDir = { x: 0, y: -1 };
      }
    }

    // first swipe starts game
    if (!running && !gameOver && !pausedForCard) {
      running = true;
    }

    touchStartX = touchStartY = null;
  }

  canvas.addEventListener("touchstart", onTouchStart, { passive: true });
  canvas.addEventListener("touchend", onTouchEnd, { passive: false });
  window.__pqcTouchStart = onTouchStart;
  window.__pqcTouchEnd = onTouchEnd;
  window.__pqcTouchTarget = canvas;

  // -------- GAME STEP --------
  function step() {
    if (!running || pausedForCard || gameOver) return;

    dir = nextDir;
    const head = { ...snake[0] };
    head.x = wrap(head.x + dir.x, COLS);
    head.y = wrap(head.y + dir.y, ROWS);

    // self collision
    if (snake.some((seg) => seg.x === head.x && seg.y === head.y)) {
      gameOver = true;
      conceptTitle.textContent = "You hit yourself!";
      conceptDesc.textContent =
        "Classic Snake moment. Press SPACE (or tap swipe again) to restart the snake. Your unlocked PQC concepts stay.";
      return;
    }

    snake.unshift(head);

    // food?
    if (food && head.x === food.x && head.y === food.y) {
      if (currentNodeIndex < roadmap.length) {
        const node = roadmap[currentNodeIndex];
        unlockedCount++;
        currentNodeIndex++;
        conceptTitle.textContent = node.label;
        conceptDesc.textContent = node.desc;
        updateXP();
        showCard(node);
      }

      // All concepts done
      if (currentNodeIndex >= roadmap.length) {
        conceptTitle.textContent = "Roadmap complete!";
        conceptDesc.textContent =
          "You’ve eaten every PQC node. Time to try the real PQC Arcade: generators, labs, scanners and dashboards.";
        updateXP();
        if (backBtn) backBtn.classList.remove("hidden");
        showFinalCard();
      }

      spawnFood();
    } else {
      snake.pop();
    }
  }

  // -------- DRAW --------
  function draw() {
    // LCD area
    ctx.fillStyle = LCD_BG;
    ctx.fillRect(0, 0, W, H);

    // Border
    ctx.strokeStyle = LCD_BORDER;
    ctx.lineWidth = 3;
    ctx.strokeRect(offsetX - 1.5, offsetY - 1.5, boardW + 3, boardH + 3);

    // Grid
    ctx.strokeStyle = LCD_GRID;
    ctx.lineWidth = 1;
    for (let x = 0; x <= COLS; x++) {
      const px = offsetX + x * CELL;
      ctx.beginPath();
      ctx.moveTo(px, offsetY);
      ctx.lineTo(px, offsetY + boardH);
      ctx.stroke();
    }
    for (let y = 0; y <= ROWS; y++) {
      const py = offsetY + y * CELL;
      ctx.beginPath();
      ctx.moveTo(offsetX, py);
      ctx.lineTo(offsetX + boardW, py);
      ctx.stroke();
    }

    // Food
    if (food) {
      const fx = offsetX + food.x * CELL;
      const fy = offsetY + food.y * CELL;
      ctx.fillStyle = LCD_DARK;
      ctx.fillRect(fx + 3, fy + 3, CELL - 6, CELL - 6);
    }

    // Snake
    ctx.fillStyle = LCD_DARK;
    snake.forEach((seg, idx) => {
      const px = offsetX + seg.x * CELL;
      const py = offsetY + seg.y * CELL;
      if (idx === 0) {
        ctx.fillRect(px + 2, py + 2, CELL - 4, CELL - 4);
      } else {
        ctx.fillRect(px + 4, py + 4, CELL - 8, CELL - 8);
      }
    });

    // Status text
    ctx.fillStyle = LCD_TEXT_DIM;
    ctx.font = "10px monospace";
    ctx.fillText("PQC SNAKE 3310 · ZERO→HERO", offsetX + 4, offsetY + 12);

    if (!running && !gameOver && !pausedForCard && currentNodeIndex === 0) {
      ctx.fillText("SPACE or swipe = start", offsetX + 4, offsetY + boardH - 4);
    } else if (!running && !gameOver && !pausedForCard) {
      ctx.fillText("PAUSED", offsetX + 4, offsetY + boardH - 4);
    } else if (gameOver) {
      ctx.fillText("GAME OVER · SPACE = restart", offsetX + 4, offsetY + boardH - 4);
    }
  }

  // timers
  window.__pqcSnakeTimer = setInterval(step, 120);

  function loop() {
    draw();
    window.__pqcSnakeLoop = requestAnimationFrame(loop);
  }
  loop();

  spawnFood();
}
