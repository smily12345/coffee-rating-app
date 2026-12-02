"use strict";

const coffeeGrid = document.getElementById("coffee-grid");
const totalVotes = document.getElementById("total-votes");
const popularName = document.getElementById("popular-name");
const coffeeCount = document.getElementById("coffee-count");
const pageError = document.getElementById("page-error");

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;",
  })[character]);
}

function renderCoffees(coffees) {
  coffeeCount.textContent = coffees.length;
  coffeeGrid.innerHTML = coffees.map((coffee) => `
    <article class="coffee-card" data-coffee-id="${coffee.id}">
      <div class="coffee-image-wrap">
        <img class="coffee-image" src="${escapeHtml(coffee.image_url)}" alt="${escapeHtml(coffee.name)}" loading="lazy">
      </div>
      <div class="coffee-content">
        <h3>${escapeHtml(coffee.name)}</h3>
        <p>${escapeHtml(coffee.description || "A lovely cup, ready for your vote.")}</p>
        <div class="card-bottom">
          <span class="vote-total"><strong class="vote-count">${Number(coffee.votes)}</strong> votes</span>
          <button class="vote-button" type="button" data-vote-id="${coffee.id}" aria-label="Vote for ${escapeHtml(coffee.name)}"><span class="cup" aria-hidden="true">☕</span><span class="button-label">Vote for it</span></button>
        </div>
        <p class="card-error" role="status" aria-live="polite"></p>
      </div>
    </article>`).join("");
  coffeeGrid.setAttribute("aria-busy", "false");
  updateSummary(coffees);
}

function updateSummary(coffees) {
  const total = coffees.reduce((sum, coffee) => sum + Number(coffee.votes), 0);
  totalVotes.textContent = total.toLocaleString();
  // Stable ordering means the first coffee wins ties, including an all-zero list.
  const leader = coffees.reduce((best, coffee) => Number(coffee.votes) > Number(best.votes) ? coffee : best, coffees[0]);
  popularName.textContent = leader ? leader.name : "—";
}

async function loadCoffees() {
  try {
    const response = await fetch("/api/coffees");
    if (!response.ok) throw new Error("The coffee list could not be loaded.");
    renderCoffees(await response.json());
  } catch (error) {
    coffeeGrid.setAttribute("aria-busy", "false");
    coffeeGrid.innerHTML = "";
    pageError.textContent = `${error.message} Please refresh to try again.`;
    pageError.hidden = false;
    totalVotes.textContent = "—";
    popularName.textContent = "Unavailable";
  }
}

coffeeGrid.addEventListener("click", async (event) => {
  const button = event.target.closest("button[data-vote-id]");
  if (!button || button.disabled) return;
  const card = button.closest(".coffee-card");
  const errorBox = card.querySelector(".card-error");
  const label = button.querySelector(".button-label");
  button.disabled = true;
  button.setAttribute("aria-busy", "true");
  label.textContent = "Voting…";
  errorBox.textContent = "";
  try {
    const response = await fetch(`/api/coffees/${encodeURIComponent(button.dataset.voteId)}/vote`, {
      method: "POST",
      headers: { "Accept": "application/json" },
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Your vote could not be saved.");
    card.querySelector(".vote-count").textContent = Number(result.votes).toLocaleString();
    // Refresh aggregate values from the database-backed list after a successful vote.
    const listResponse = await fetch("/api/coffees");
    if (listResponse.ok) updateSummary(await listResponse.json());
    label.textContent = "Voted!";
    window.setTimeout(() => { if (button.isConnected) label.textContent = "Vote for it"; }, 1100);
  } catch (error) {
    errorBox.textContent = error.message || "Something went wrong. Please try again.";
    label.textContent = "Try again";
  } finally {
    button.disabled = false;
    button.removeAttribute("aria-busy");
  }
});

loadCoffees();
