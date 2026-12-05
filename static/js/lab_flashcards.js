(() => {
  const el = (id) => document.getElementById(id);
  const cards = JSON.parse(el("lab-flashcards").textContent);
  const toggle = el("flashcard-toggle");
  const answer = el("flashcard-answer-wrapper");
  let index = 0;

  function showAnswer(showing) {
    answer.classList.toggle("hidden", !showing);
    toggle.setAttribute("aria-expanded", String(showing));
    toggle.textContent = showing ? "Hide answer" : "Show answer";
  }

  function move(step) {
    index = (index + step + cards.length) % cards.length;
    el("flashcard-meta").textContent = `Card ${index + 1} / ${cards.length}`;
    el("flashcard-text").textContent = cards[index][0];
    el("flashcard-answer").textContent = cards[index][1];
    showAnswer(false);
  }

  toggle.addEventListener("click", () => showAnswer(answer.classList.contains("hidden")));
  el("flashcard-prev").addEventListener("click", () => move(-1));
  el("flashcard-next").addEventListener("click", () => move(1));
  el("flashcard-section").addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      move(event.key === "ArrowLeft" ? -1 : 1);
    }
  });
  move(0);
})();
