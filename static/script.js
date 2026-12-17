

let currentGeneratedStory = null;
let currentStoryDetails = null;


async function exploreKural() {
    const number = document.getElementById("kuralNumber").value;
    const result = document.getElementById("result");
    const storySection = document.getElementById("storySection");
    const storyResult = document.getElementById("storyResult");

    if (!number || number < 1 || number > 1330) {
        alert("Enter a valid Kural number!");
        return;
    }

    result.innerHTML = "Loading Kural...";
    storyResult.innerHTML = "";
    storySection.style.display = "none";

    try {
        const response = await fetch(`/kural/${number}`);

        if (!response.ok) {
            throw new Error("Kural not found");
        }

        const kural = await response.json();
      
        const favoriteButton = kural.is_favorite
            ? `<button class="favorite-status saved"
                    data-kural-number="${kural.number}"
                    onclick="addFavorite(${kural.number})">
                ♥ Remove from Favorites
            </button>`
            : `<button class="favorite-status"
                    data-kural-number="${kural.number}"
                    onclick="addFavorite(${kural.number})">
                ♡ Add to Favorites
            </button>`;

        result.innerHTML = `
            <h2>Kural ${kural.number}</h2>
            <h3>${kural.kural_tamil}</h3>
            <p><b>English:</b> ${kural.translation}</p>
            <p><b>Meaning:</b> ${kural.explanation}</p>
            <div class="favorite-status-container">
                ${favoriteButton}
            </div>
        `;

        storySection.style.display = "block";

    } catch (error) {
        result.innerHTML = "Unable to load Kural.";
        console.error(error);
    }
}



// Clear old content immediately when the number changes
document.getElementById("kuralNumber").addEventListener("input", function () {
    document.getElementById("result").innerHTML = "";
    document.getElementById("storyResult").innerHTML = "";
    document.getElementById("storySection").style.display = "none";
});

// Generate AI Story

async function generateStory() {
    const number = document.getElementById("kuralNumber").value;
    const language = document.getElementById("language").value;
    const storyType = document.getElementById("storyType").value;
    const storyResult = document.getElementById("storyResult");
    const generateButton = document.getElementById("generateButton");

    if (!number) {
        alert("Please select a Kural first!");
        return;
    }

    storyResult.innerHTML = "Generating your story... Please wait.";
    generateButton.disabled = true;
    generateButton.innerText = "Generating...";

    try {
        const response = await fetch("/generate-story", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                number: Number(number),
                language: language,
                storyType: storyType
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Story generation failed");
        }

        currentGeneratedStory = data.story;

        currentStoryDetails = {
            number: Number(number),
            language: language,
            storyType: storyType
        };

        storyResult.innerHTML = `
            <h2>${language === "Tamil" ? "உங்கள் கதை" : "Your Story"}</h2>

            <div class="generated-story">
                ${data.story.replace(/&/g, "&amp;")
                    .replace(/</g, "&lt;")
                    .replace(/>/g, "&gt;")
                    .replace(/\n/g, "<br>")}
            </div>

            <button id="saveStoryButton" onclick="saveGeneratedStory()">
                Save Story ❤️
            </button>
        `;

    } catch (error) {
        storyResult.innerHTML =
            `<p>Unable to generate story: ${error.message}</p>`;
        console.error(error);

    } finally {
        generateButton.disabled = false;
        generateButton.innerText = "Generate My Story ✨";
    }
}


// Load all Thirukkural chapters
async function loadChapters() {

    const chapterList = document.getElementById("chapterList");

    try {
        const response = await fetch("/chapters");

        if (!response.ok) {
            throw new Error("Unable to load chapters");
        }

        const chapters = await response.json();

        chapterList.innerHTML = "";

        chapters.forEach((chapter, index) => {

            const card = document.createElement("div");
            card.className = "chapter-card";
            card.dataset.divisionVisible = "true";  
            card.innerHTML = `
                <span>Chapter ${index + 1}</span>
                <h4>${chapter.chapter_tamil}</h4>
                <p>Kurals ${chapter.start_number} - ${chapter.end_number}</p>
                <p>${chapter.total_kurals} Kurals</p>
                <button class="chapter-button">View Kurals</button>
            `;

           card.addEventListener("click", function () {
    window.location.href = `/chapter-page/${chapter.start_number}`;
});

            chapterList.appendChild(card);

        });


    } catch (error) {

        chapterList.innerHTML = "Unable to load chapters.";
        console.error(error);

    }
}



async function loadChapterKurals(startNumber) {

    const result = document.getElementById("result");
    const storySection = document.getElementById("storySection");
    const chapterBrowser = document.querySelector(".chapter-browser");

    result.innerHTML = "Loading chapter Kurals...";
    storySection.style.display = "none";
    chapterBrowser.style.display = "none";
    result.style.display = "block";

    try {

        const response = await fetch(`/chapter/${startNumber}`);

        if (!response.ok) {
            throw new Error("Unable to load chapter");
        }

        const kurals = await response.json();

        result.innerHTML = `
            <button onclick="backToChapters()" class="back-button">
                ← Back to Chapters
            </button>

            <h2>Chapter: ${kurals[0].chapter_tamil}</h2>

            <p>Explore the 10 Kurals in this chapter.</p>

            ${kurals.map(kural => `
                <div class="chapter-kural">
                    <h3>Kural ${kural.number}</h3>
                    <h4>${kural.kural_tamil}</h4>
                    <p><b>English:</b> ${kural.translation || "Not available"}</p>

                    <button onclick="selectKural(${kural.number})">
                        Generate Story
                    </button>
                </div>
            `).join("")}
        `;

        result.scrollIntoView({ behavior: "smooth" });

    } catch (error) {

        result.innerHTML = `
            <p>Unable to load this chapter.</p>
            <button onclick="backToChapters()">Back to Chapters</button>
        `;

        console.error(error);
    }
}

function backToChapters() {

    document.getElementById("result").innerHTML = "";

    document.getElementById("storySection").style.display = "none";

    const chapterBrowser = document.querySelector(".chapter-browser");

    chapterBrowser.style.display = "block";

    chapterBrowser.scrollIntoView({ behavior: "smooth" });
}



function selectKural(number) {

    const kuralInput = document.getElementById("kuralNumber");
    const storySection = document.getElementById("storySection");
    const storyResult = document.getElementById("storyResult");

    if (!kuralInput || !storySection || !storyResult) {
        return;
    }

    kuralInput.value = number;
    storySection.style.display = "block";
    storyResult.innerHTML = "";

    storySection.scrollIntoView({
        behavior: "smooth"
    });
}



function filterChapters(startChapter, endChapter, selectedCard) {

    const cards = document.querySelectorAll(".division-card");

    cards.forEach(card => {
        card.classList.remove("active-division");
    });

    selectedCard.classList.add("active-division");

    // Clear search
    document.getElementById("chapterSearch").value = "";

    const chapterCards = document.querySelectorAll(".chapter-card");

    chapterCards.forEach((card, index) => {

        const chapterNumber = index + 1;

        const isInDivision =
            chapterNumber >= startChapter &&
            chapterNumber <= endChapter;

        card.dataset.divisionVisible = isInDivision;

        card.style.display = isInDivision ? "block" : "none";

    });

    document.querySelector(".chapter-browser").scrollIntoView({
        behavior: "smooth"
    });
}



function searchChapters() {

    const searchValue = document
        .getElementById("chapterSearch")
        .value.trim()
        .toLowerCase();

    const chapterCards = document.querySelectorAll(".chapter-card");

    chapterCards.forEach((card, index) => {

        const chapterName = card.querySelector("h4").textContent.toLowerCase();

        const chapterNumber = String(index + 1);

        const matchesName = chapterName.includes(searchValue);

        // Exact match for chapter numbers
        const matchesNumber = chapterNumber === searchValue;

        const isInDivision = card.dataset.divisionVisible !== "false";

        card.style.display =
            (matchesName || matchesNumber) && isInDivision
                ? "block"
                : "none";

    });
}




// Load chapters when the page opens
document.addEventListener("DOMContentLoaded", function () {

    if (document.getElementById("chapterList")) {
        loadChapters();
    }

});


async function addFavorite(number) {
    try {
        const response = await fetch(`/favorite/${number}`, {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok) {
            if (response.status === 401) {
                window.location.href = "/login";
                return;
            }

            throw new Error(data.error || "Unable to update favorite.");
        }

        // Update all visible buttons for this Kural
        const buttons = document.querySelectorAll(
            `[data-kural-number="${number}"]`
        );

        buttons.forEach(button => {
            if (data.is_favorite) {
                button.textContent = "♥ Remove from Favorites";
                button.classList.add("saved");
            } else {
                button.textContent = "♡ Add to Favorites";
                button.classList.remove("saved");
            }

            button.disabled = false;
        });

    } catch (error) {
        alert(error.message);
        console.error(error);
    }
}

async function saveGeneratedStory() {

    if (!currentGeneratedStory || !currentStoryDetails) {
        alert("No generated story found!");
        return;
    }

    const button = document.getElementById("saveStoryButton");

    button.disabled = true;
    button.innerText = "Saving...";

    try {
        const response = await fetch("/save-story", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                ...currentStoryDetails,
                story: currentGeneratedStory
            })
        });

        const result = await response.json();

        if (response.status === 401) {
            window.location.href = "/login";
            return;
        }

        if (!response.ok) {
            throw new Error(result.error || "Unable to save story.");
        }

        alert(result.message);

    } catch (error) {
        alert(error.message);
        console.error(error);

    } finally {
        if (button) {
            button.disabled = false;
            button.innerText = "Save Story ❤️";
        }
    }
}