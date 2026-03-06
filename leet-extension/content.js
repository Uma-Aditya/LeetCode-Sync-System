let submitted = false;

const observer = new MutationObserver((mutations) => {
    const successElement = document.querySelector('[data-e2e-locator="submission-result"]');

    if (successElement && successElement.innerText.includes("Accepted") && !submitted) {
        submitted = true;
        console.log("LeetSync: Success Detected!");
        // Wait 2s for stats and animations to finish
        setTimeout(() => extractAndSend(), 2000);
    }
});

function extractAndSend() {
    const titleRaw = document.title.split("-")[0].trim();
    const currentUrl = window.location.href;

    // Difficulty Scraper
    let difficulty = "Medium";
    const diffElement = document.querySelector('.text-olive, .text-yellow, .text-pink, .text-green-s, .text-yellow-s, .text-red-s');
    if (diffElement) difficulty = diffElement.innerText;

    // --- FIXED LANGUAGE SELECTOR ---
    let language = "Unknown";

    // Strategy 1: Look for the language in the submission detail (top-left usually)
    const resultLang = document.querySelector('[data-e2e-locator="submission-language"], .testcase-info-container .text-sm');
    if (resultLang) language = resultLang.innerText;

    // Strategy 2: Look for the dropdown button in the editor toolbar
    if (language === "Unknown") {
        const langBtn = document.querySelector('button[id*="headlessui-listbox-button"] span, #editor-toolbar-language');
        if (langBtn) language = langBtn.innerText;
    }

    // Strategy 3: Try to infer from the code class (sometimes CodeMirror lines have language hints, though rare in DOM)
    // Fallback: Default to python3 if absolutely nothing found, or keep Unknown to let server handle it
    if (language === "Unknown") language = "python3";

    // Clean up language string (e.g. "Java 12 ms" -> "Java")
    language = language.split("\n")[0].trim();

    // Stats Scraper
    const successElement = document.querySelector('[data-e2e-locator="submission-result"]');
    let stats = "Stats not found";
    if (successElement) {
        const text = successElement.innerText;
        // Regex to find "3 ms" or "300 ms" and "42.5 MB"
        const runtimeMatch = text.match(/(\d+\.?\d*)\s*ms/);
        const memoryMatch = text.match(/(\d+\.?\d*)\s*MB/);

        if (runtimeMatch && memoryMatch) {
            stats = `Runtime: ${runtimeMatch[0]}, Memory: ${memoryMatch[0]}`;
        }
    }

    // Code Scraper
    const lines = document.querySelectorAll('.view-line');
    let code = "";
    lines.forEach(line => {
        code += line.innerText.replace(/\u00a0/g, " ") + "\n";
    });

    if (code.length < 5) return;

    // Send to Server
    console.log(`LeetSync: Sending ${titleRaw} (${language})...`);

    fetch('http://localhost:5000/sync', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            title: titleRaw,
            code: code,
            lang: language,
            difficulty: difficulty,
            url: currentUrl,
            stats: stats
        })
    })
        .then(res => {
            if (res.ok) {
                console.log("LeetSync: Data sent successfully!");
                alert(`LeetSync: Successfully pushed ${titleRaw} to GitHub!`);
            } else {
                console.error("LeetSync: Server error", res.status);
            }
        })
        .catch(err => console.error("LeetSync Error:", err));
}

observer.observe(document.body, { childList: true, subtree: true });