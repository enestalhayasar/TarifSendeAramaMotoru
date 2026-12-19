const form = document.querySelector("#search-form");
const status = document.querySelector("#status");
const results = document.querySelector("#results");

function apiUrl(query, method) {
  const params = new URLSearchParams({ q: query, yontem: method });
  return `/api/arama?${params}`;
}

function render(items) {
  results.replaceChildren(...items.map(item => {
    const card = document.createElement("article");
    card.className = "card";
    const score = document.createElement("span");
    score.className = "score";
    score.textContent = item.skor.toFixed(4);
    const title = document.createElement("h2");
    title.textContent = item.ad;
    const category = document.createElement("div");
    category.className = "meta";
    category.textContent = item.kategori || "Kategori belirtilmemiş";
    const ingredients = document.createElement("p");
    const label = document.createElement("strong");
    label.textContent = "Malzemeler: ";
    ingredients.append(label, item.malzemeler.join(", "));
    card.append(score, title, category, ingredients);
    return card;
  }));
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const query = document.querySelector("#query").value.trim();
  const method = document.querySelector("#method").value;
  status.textContent = "Aranıyor...";
  results.innerHTML = "";
  try {
    const response = await fetch(apiUrl(query, method));
    const data = await response.json();
    if (!response.ok) throw new Error(data.hata || "Arama başarısız.");
    render(data.sonuclar);
    status.textContent = `${data.sonuclar.length} sonuç bulundu.`;
  } catch (error) {
    status.textContent = `Bağlantı kurulamadı: ${error.message}`;
  }
});
