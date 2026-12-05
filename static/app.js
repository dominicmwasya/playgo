document.addEventListener("DOMContentLoaded", () => {

    // PlayGo application controller

    const $ = id => document.getElementById(id);

    const elements = {
        createModal: $("createGameModal"),
        joinModal: $("joinGameModal"),
        confirmationModal: $("confirmationModal"),
        waitingModal: $("waitingRoomModal"),
        gameplayScreen: $("gameplayScreen"),

        createForm: $("createGameForm"),
        joinForm: $("joinGameForm"),

        createButton: $("navCreateButton"),
        heroCreateButton: $("heroCreateButton"),
        joinButton: $("navJoinButton"),
        heroJoinButton: $("heroJoinButton"),

        closeCreate: $("closeCreateModal"),
        closeJoin: $("closeJoinModal"),
        closeWaiting: $("closeWaitingRoom"),
        closeConfirmation: $("closeConfirmation"),

        confirmationAction: $("confirmationAction"),

        questionCount: $("questionCount"),
        questionCountValue: $("questionCountValue"),

        waitingRoomCode: $("waitingRoomCode"),
        waitingPlayers: $("waitingPlayersList"),
        startGameButton: $("startGameButton")
    };

    // The question bank holds 20 questions per topic, so the slider cannot
    // honestly offer more. This is the one place to change when the AI
    // question generator removes that limit.
    const MAX_QUESTIONS = 20;

    // How long a saved game stays resumable. After this the page starts fresh,
    // so an old tab cannot drag someone back into a game from hours ago.
    const SESSION_KEY = "playgo-session";
    const SESSION_MAX_AGE_MS = 6 * 60 * 60 * 1000;

    let currentRoomCode = null;
    let currentPlayerId = null;

    // Only the page that created the game receives this. The server refuses
    // to start the game or move to the next question without it.
    let hostToken = null;

    let isHost = false;

    let currentQuestion = 0;
    let totalQuestions = 5;

    let selectedOption = null;
    let questionSubmitted = false;
    let questionExpired = false;
    let advancingQuestion = false;

    // True once the results screen (or the "game lost" screen) has taken over.
    // It stops a second poll that was already in flight from drawing it twice.
    let gameFinished = false;

    let timeRemaining = 15;

    let questionTimer = null;
    let playerRefreshInterval = null;
    let questionRefreshInterval = null;
    let leaderboardInterval = null;
    let finishWatcherInterval = null;
    let progressWatcherInterval = null;


    // Styles for the pieces added by this file (error boxes, toast, results
    // screen). They are injected here so this update is a single file to paste.
    // Once you are happy with them, they can move into styles.css.
    function injectStyles() {

        const style = document.createElement("style");

        style.textContent = `
            .form-error {
                display: none;
                margin: 0 0 14px;
                padding: 11px 14px;
                border-radius: 10px;
                font-size: 13px;
                font-weight: 600;
                color: #fecaca;
                background: rgba(239, 68, 68, 0.14);
                border: 1px solid rgba(239, 68, 68, 0.35);
            }
            .form-error.visible { display: block; }

            .toast {
                position: fixed;
                left: 50%;
                bottom: 28px;
                transform: translateX(-50%) translateY(20px);
                max-width: min(92vw, 460px);
                padding: 13px 18px;
                border-radius: 12px;
                font-size: 14px;
                font-weight: 600;
                color: #fecaca;
                background: #2a1020;
                border: 1px solid rgba(239, 68, 68, 0.4);
                opacity: 0;
                pointer-events: none;
                transition: opacity 0.25s ease, transform 0.25s ease;
                z-index: 30000;
            }
            .toast.visible {
                opacity: 1;
                transform: translateX(-50%) translateY(0);
            }
            .toast.info {
                color: #e9e5ff;
                background: var(--surface-light);
                border-color: rgba(167, 139, 250, 0.45);
            }

            .results-overlay {
                position: fixed;
                inset: 0;
                z-index: 20000;
                display: none;
                overflow-y: auto;
                padding: 40px 7%;
                background:
                    radial-gradient(
                        ellipse at 50% 0%,
                        rgba(139, 92, 246, 0.22),
                        transparent 55%
                    ),
                    var(--background);
            }
            .results-overlay.visible { display: block; }

            .results-panel {
                max-width: 560px;
                margin: 0 auto;
                text-align: center;
            }
            .results-kicker {
                color: var(--primary-light);
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 0.14em;
            }
            .results-title {
                margin: 10px 0 8px;
                font-size: clamp(30px, 6vw, 44px);
                line-height: 1.1;
            }
            .results-summary {
                margin: 0 0 26px;
                color: var(--muted);
            }
            .results-list {
                margin: 0 0 26px;
                padding: 0;
                list-style: none;
                text-align: left;
            }
            .results-row {
                display: flex;
                align-items: center;
                gap: 14px;
                padding: 14px 16px;
                margin-bottom: 10px;
                border-radius: 14px;
                background: var(--surface);
                border: 1px solid var(--border);
            }
            .results-row.me {
                background: var(--surface-light);
                border-color: var(--primary-light);
            }
            .results-rank {
                width: 34px;
                font-size: 20px;
                font-weight: 700;
                text-align: center;
            }
            .results-name {
                flex: 1;
                font-weight: 700;
                overflow-wrap: anywhere;
            }
            .results-score {
                font-weight: 800;
                color: var(--secondary);
            }

            .game-answer-option.correct {
                border: 2px solid #4ade80 !important;
                background: rgba(34, 197, 94, 0.2) !important;
                opacity: 1 !important;
            }
            .game-answer-option.correct .answer-letter {
                background: #4ade80;
                color: #07140b;
            }
            .game-answer-option.wrong {
                border: 2px solid #f87171 !important;
                background: rgba(239, 68, 68, 0.16) !important;
                opacity: 1 !important;
            }
            .game-answer-option.wrong .answer-letter {
                background: #f87171;
                color: #2a0a0a;
            }
            .game-answer-option.dimmed {
                opacity: 0.4 !important;
            }
            /* A tick or cross as well as a colour, so the result is clear
               to anyone who cannot tell green from red. */
            .game-answer-option.correct::after,
            .game-answer-option.wrong::after {
                margin-left: auto;
                font-size: 20px;
                font-weight: 800;
            }
            .game-answer-option.correct::after { content: "✓"; color: #4ade80; }
            .game-answer-option.wrong::after { content: "✕"; color: #f87171; }

            .answer-explanation {
                display: none;
                margin-top: 12px;
                padding: 14px 16px;
                border-radius: 12px;
                border-left: 3px solid var(--primary-light);
                background: var(--surface-light);
                color: var(--text);
                font-size: 14px;
                line-height: 1.5;
            }
            .answer-explanation.visible { display: block; }
            .answer-explanation strong { color: var(--primary-light); }

            .invite-actions {
                display: flex;
                flex-wrap: wrap;
                gap: 8px;
                margin: 4px 0 18px;
            }
            .invite-actions .button {
                flex: 1 1 130px;
                padding: 10px 12px;
                font-size: 14px;
            }

            .answer-progress {
                display: none;
                margin: 12px 0 0;
                color: var(--muted);
                font-size: 14px;
                text-align: center;
            }
            .answer-progress.visible { display: block; }
        `;

        document.head.appendChild(style);

    }


    // Small helper that builds an element with plain text. Using textContent
    // (never innerHTML) matters because player names are typed by strangers.
    function makeElement(tag, className, text) {

        const node = document.createElement(tag);

        if (className) node.className = className;

        if (text !== undefined) node.textContent = text;

        return node;

    }


    // Errors and messages

    // Inline error boxes live inside the forms, so a mistake shows up right
    // where the person is looking instead of in a blocking pop-up.
    function addErrorBox(form) {

        if (!form || form.querySelector(".form-error")) return;

        const box = makeElement("p", "form-error");

        box.setAttribute("role", "alert");

        const submit = form.querySelector("button[type='submit']");

        if (submit) {
            submit.before(box);
        } else {
            form.append(box);
        }

    }


    function showFormError(form, message) {

        const box = form?.querySelector(".form-error");

        if (!box) return;

        box.textContent = message;

        box.classList.add("visible");

    }


    function clearFormError(form) {

        form?.querySelector(".form-error")?.classList.remove("visible");

    }


    // Toasts are for problems that happen mid-game, where no form is open.
    const toast = makeElement("div", "toast");

    toast.setAttribute("role", "status");

    document.body.appendChild(toast);

    let toastTimer = null;

    // The "info" kind is a calm purple message that stays until hideToast() is
    // called (used while reconnecting). The default is a red error that fades
    // away by itself after a few seconds.
    function showToast(message, kind = "error") {

        toast.textContent = message;

        toast.classList.toggle("info", kind === "info");

        toast.classList.add("visible");

        clearTimeout(toastTimer);

        if (kind !== "info") {
            toastTimer = setTimeout(hideToast, 4500);
        }

    }


    function hideToast() {

        clearTimeout(toastTimer);

        toast.classList.remove("visible");

    }


    // Saving the room and player id lets a page that was refreshed (or
    // reloaded by the phone after a long time in the background) find its way
    // back into the game. sessionStorage is used instead of localStorage so two
    // tabs in one browser stay separate players, and every call is wrapped in
    // try/catch because some private-browsing modes refuse to store anything.
    function saveSession() {

        try {

            sessionStorage.setItem(SESSION_KEY, JSON.stringify({
                roomCode: currentRoomCode,
                playerId: currentPlayerId,
                isHost,
                hostToken,
                savedAt: Date.now()
            }));

        } catch (error) {

            console.error("Could not save the session:", error);

        }

    }


    function clearSession() {

        try {

            sessionStorage.removeItem(SESSION_KEY);

        } catch (error) {

            console.error("Could not clear the session:", error);

        }

    }


    function readSession() {

        try {

            const saved = JSON.parse(sessionStorage.getItem(SESSION_KEY) || "null");

            if (!saved || !saved.roomCode || !saved.playerId) return null;

            if (Date.now() - saved.savedAt > SESSION_MAX_AGE_MS) {
                clearSession();
                return null;
            }

            return saved;

        } catch (error) {

            return null;

        }

    }


    // API helpers

    async function apiRequest(url, options = {}) {

        // cache: "no-store" stops the browser from reusing an old reply for the
        // same URL. These endpoints are polled every second and the answer
        // changes constantly, so a reused "this question has ended" reply
        // would make a page look stuck even though the server moved on.
        const response = await fetch(url, {
            ...options,
            cache: "no-store",
            headers: {
                "Content-Type": "application/json",
                ...(options.headers || {})
            }
        });

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {

            // FastAPI sends detail as a plain sentence for errors we raise, but
            // as a list of objects for input validation errors. A list would
            // print as "[object Object]", so give those a readable message.
            const message =
                typeof data.detail === "string"
                    ? data.detail
                    : "Please check the details you entered.";

            const error = new Error(message);

            // Keeping the HTTP status lets callers tell "game not found" (404)
            // from "question ended" (410) without comparing message text.
            error.status = response.status;

            throw error;
        }

        return data;
    }


    // Sent with the host's actions. Players have no token, so the server turns
    // their attempts down with a 403.
    function hostHeaders() {

        return hostToken ? { "X-Host-Token": hostToken } : {};

    }


    function showModal(modal) {
        modal?.classList.add("active");
    }


    function hideModal(modal) {
        modal?.classList.remove("active");
    }


    function escapeHTML(value) {

        return String(value).replace(/[&<>"']/g, character => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        })[character]);

    }


    function stopIntervals() {

        clearInterval(questionTimer);
        clearInterval(playerRefreshInterval);
        clearInterval(questionRefreshInterval);
        clearInterval(leaderboardInterval);
        clearInterval(finishWatcherInterval);
        clearInterval(progressWatcherInterval);

    }


    // Starting or joining a game always begins from a clean slate. Without
    // this, state left over from an earlier game (a hidden start button, an old
    // question number) leaks into the next one when the page is not reloaded.
    function resetGameState() {

        stopIntervals();

        currentRoomCode = null;
        currentPlayerId = null;
        hostToken = null;
        isHost = false;

        currentQuestion = 0;
        totalQuestions = 5;

        selectedOption = null;
        questionSubmitted = false;
        questionExpired = false;
        advancingQuestion = false;
        gameFinished = false;

        resultsOverlay.classList.remove("visible");

        // Joining as a player hides this button. A host who created a game
        // afterwards would otherwise have no way to start it.
        if (elements.startGameButton) {
            elements.startGameButton.style.display = "";
        }

    }


    function showConfirmation(title, message, details = "") {

        if ($("confirmationTitle")) {
            $("confirmationTitle").textContent = title;
        }

        if ($("confirmationMessage")) {
            $("confirmationMessage").textContent = message;
        }

        if ($("confirmationDetails")) {
            $("confirmationDetails").textContent = details;
        }

        showModal(elements.confirmationModal);

    }


    // The answer reveal. Once a question has ended, the server will tell this
    // player the correct answer and why it is correct. Until then none of it
    // is in the browser, so nobody can read the answer early.

    // The feedback box is hidden by the stylesheet unless it has the "visible"
    // class, so every message shown through it must set that class.
    function setFeedback(text, kind) {

        const box = $("gameAnswerFeedback");

        box.textContent = text;

        box.classList.remove("success", "error");

        if (kind) box.classList.add(kind);

        box.classList.add("visible");

    }


    function ensureExplanationBox() {

        if ($("gameExplanation")) return;

        const feedback = $("gameAnswerFeedback");

        if (!feedback) return;

        const box = makeElement("div", "answer-explanation");

        box.id = "gameExplanation";

        feedback.after(box);

    }


    // "3 of 5 answered" under the answer buttons, so everyone can see whether
    // the room is still thinking. Only a count is shown, never who picked what.
    function ensureAnswerProgress() {

        if ($("answerProgress")) return;

        const feedback = $("gameAnswerFeedback");

        if (!feedback) return;

        const line = makeElement("p", "answer-progress");

        line.id = "answerProgress";

        feedback.before(line);

    }


    function setAnswerProgress(data) {

        const line = $("answerProgress");

        // A reply can arrive after the question has already ended and the
        // reveal has replaced the counter. Without the questionExpired check
        // that late reply would bring the counter back on top of the reveal.
        if (!line || !data.player_count || questionExpired) return;

        line.textContent = `${data.answered_count} of ${data.player_count} answered`;

        line.classList.add("visible");

    }


    function hideAnswerProgress() {

        $("answerProgress")?.classList.remove("visible");

    }


    // Players already poll for the question, which carries the count. The host
    // does not poll, so the host's page asks on its own while a question is open.
    async function refreshAnswerProgress() {

        if (!currentRoomCode || questionExpired) return;

        try {

            const data = await apiRequest(
                `/api/games/${currentRoomCode}/question`
            );

            if (data.question_number === currentQuestion) setAnswerProgress(data);

        } catch (error) {

            // The question ended between two checks. Nothing to show.

        }

    }


    // Put the answer buttons and message boxes back to their plain state, ready
    // for the next question.
    function clearReveal() {

        hideAnswerProgress();

        const feedback = $("gameAnswerFeedback");

        feedback?.classList.remove("visible", "success", "error");

        $("gameExplanation")?.classList.remove("visible");

        document.querySelectorAll(".game-answer-option").forEach(button => {
            button.classList.remove("correct", "wrong", "dimmed");
        });

    }


    function applyReveal(result) {

        // The reply may arrive after the next question has already started,
        // in which case it belongs to a question that is no longer on screen.
        if (result.question_number !== currentQuestion) return;

        hideAnswerProgress();

        // Safe to put the full question back now, because it has ended. This
        // also lets a page that was refreshed between questions show it.
        $("gameQuestion").textContent = result.question;

        document.querySelectorAll(".game-answer-option").forEach(button => {

            const index = Number(button.dataset.option);

            const answerText = button.querySelector(".answer-text");

            if (answerText) answerText.textContent = result.options[index] || "";

            button.classList.remove("selected", "correct", "wrong", "dimmed");

            if (index === result.correct_answer) {
                button.classList.add("correct");
            } else if (index === result.selected_option) {
                button.classList.add("wrong");
            } else {
                button.classList.add("dimmed");
            }

        });

        const correctText = result.options[result.correct_answer];

        if (result.selected_option === null || result.selected_option === undefined) {

            setFeedback(`⏱ Time's up! The correct answer was ${correctText}.`, "error");

        } else if (result.is_correct) {

            // points_awarded already includes the streak bonus.
            const bonus = result.streak_bonus > 0
                ? ` (includes a ${result.streak_bonus}-point streak bonus)`
                : "";

            setFeedback(`✅ Correct! +${result.points_awarded} points${bonus}`, "success");

        } else {

            setFeedback(`❌ Not quite. The correct answer was ${correctText}.`, "error");

        }

        const box = $("gameExplanation");

        if (box && result.explanation) {

            box.replaceChildren(
                makeElement("strong", "", "Why: "),
                document.createTextNode(result.explanation)
            );

            box.classList.add("visible");

        }

    }


    async function loadQuestionResult(questionNumber, attempt = 0) {

        if (!currentRoomCode || gameFinished) return;

        try {

            const result = await apiRequest(
                `/api/games/${currentRoomCode}/questions/${questionNumber}/result` +
                `?player_id=${encodeURIComponent(currentPlayerId)}`
            );

            applyReveal(result);

        } catch (error) {

            // 409 means the server's clock says the question is still open.
            // The page's countdown can reach zero a moment before the server's
            // does, so try again shortly instead of giving up.
            if (error.status === 409 && attempt < 6) {

                setTimeout(
                    () => loadQuestionResult(questionNumber, attempt + 1),
                    500
                );

            } else if (error.status !== 409) {

                console.error("Could not load the answer:", error);

            }

        }

    }


    // Full-screen gameplay

    function showGameplay() {

        hideModal(elements.waitingModal);
        hideModal(elements.confirmationModal);
        hideModal(elements.createModal);
        hideModal(elements.joinModal);

        document.querySelectorAll(
            "nav, .hero, .how-it-works, .features, body > footer"
        ).forEach(element => {
            element.style.display = "none";
        });

        elements.gameplayScreen?.classList.add("active");

        if ($("gameplayRoomCode")) {
            $("gameplayRoomCode").textContent = currentRoomCode;
        }

    }


    // Results screen, shown to every player when the host ends the game.
    // It sits on top of the gameplay screen instead of rewriting it, so the
    // answer buttons are never destroyed and the page can host another game.
    const resultsOverlay = makeElement("div", "results-overlay");

    resultsOverlay.setAttribute("role", "dialog");
    resultsOverlay.setAttribute("aria-live", "polite");

    document.body.appendChild(resultsOverlay);


    function ordinal(number) {

        const lastTwo = number % 100;

        if (lastTwo >= 11 && lastTwo <= 13) return `${number}th`;

        const suffix = { 1: "st", 2: "nd", 3: "rd" }[number % 10] || "th";

        return `${number}${suffix}`;

    }


    function showResultsPanel(kicker, title, summary, rows, buttonLabel) {

        const panel = makeElement("div", "results-panel");

        panel.append(
            makeElement("span", "results-kicker", kicker),
            makeElement("h1", "results-title", title),
            makeElement("p", "results-summary", summary)
        );

        if (rows.length) {

            const list = makeElement("ol", "results-list");

            rows.forEach(row => list.append(row));

            panel.append(list);

        }

        const button = makeElement(
            "button",
            "button button-primary button-large",
            buttonLabel
        );

        // A full reload is the simplest correct way back to the start: it
        // clears every timer and variable at once.
        button.addEventListener("click", () => {

            // Forget the finished game first, or the fresh page would try to
            // resume it and land straight back on this screen.
            clearSession();

            window.location.href = "/";

        });

        panel.append(button);

        resultsOverlay.replaceChildren(panel);

        resultsOverlay.classList.add("visible");

        resultsOverlay.scrollTop = 0;

    }


    async function showGameFinished() {

        // Set before the first await, so a poll that was already in flight
        // cannot start a second copy of this screen while we fetch scores.
        if (gameFinished) return;

        gameFinished = true;

        stopIntervals();

        let leaderboard = [];

        try {

            const data = await apiRequest(
                `/api/games/${currentRoomCode}/leaderboard`
            );

            leaderboard = data.leaderboard;

        } catch (error) {

            // The game is over either way, so still show the screen with the
            // message below rather than leaving people on the last question.
            console.error("Could not load the final scores:", error);

        }

        const myIndex = leaderboard.findIndex(
            player => player.player_id === currentPlayerId
        );

        const me = myIndex >= 0 ? leaderboard[myIndex] : null;

        const medals = ["🥇", "🥈", "🥉"];

        // Rank by score, not by list position, so two players on the same
        // points share a rank instead of one being told they came second.
        const rankOf = index =>
            1 + leaderboard.filter(
                player => player.score > leaderboard[index].score
            ).length;

        const rows = leaderboard.map((player, index) => {

            const row = makeElement(
                "li",
                "results-row" + (index === myIndex ? " me" : "")
            );

            row.append(
                makeElement("span", "results-rank", medals[rankOf(index) - 1] || String(rankOf(index))),
                makeElement("span", "results-name", player.player_name),
                makeElement("span", "results-score", `${player.score} pts`)
            );

            return row;

        });

        let title = "Game over";

        if (leaderboard.length > 1) {

            const tiedAtTop = leaderboard[1].score === leaderboard[0].score;

            if (tiedAtTop) {
                title = "A tie for first place!";
            } else if (myIndex === 0) {
                title = "You won! 🏆";
            } else {
                title = `${leaderboard[0].player_name} wins! 🏆`;
            }

        } else if (leaderboard.length === 1) {

            title = `${leaderboard[0].player_name} finished with ${leaderboard[0].score} pts`;

        }

        let summary = "Here are the final scores.";

        if (!leaderboard.length) {
            summary = "The game has finished, but the final scores could not be loaded.";
        } else if (me && leaderboard.length > 1) {

            const tied = leaderboard.filter(player => player.score === me.score).length > 1;

            summary = tied
                ? `You tied for ${ordinal(rankOf(myIndex))} place with ${me.score} points.`
                : `You finished ${ordinal(rankOf(myIndex))} of ${leaderboard.length} with ${me.score} points.`;

        }

        showResultsPanel("FINAL RESULTS", title, summary, rows, "Play again");

    }


    // Shown when the server no longer knows this game. On Render's free plan
    // that happens after an idle spin-down or a restart, because games live
    // in memory only.
    function showGameLost() {

        if (gameFinished) return;

        gameFinished = true;

        stopIntervals();

        clearSession();

        showResultsPanel(
            "GAME NOT FOUND",
            "This game is no longer available",
            "The server may have restarted or gone to sleep, which clears running games. Start a new game to keep playing.",
            [],
            "Back to home"
        );

    }


    // Modal controls

    elements.createButton?.addEventListener("click", () => {
        showModal(elements.createModal);
    });

    elements.heroCreateButton?.addEventListener("click", () => {
        showModal(elements.createModal);
    });

    elements.joinButton?.addEventListener("click", () => {
        showModal(elements.joinModal);
    });

    elements.heroJoinButton?.addEventListener("click", () => {
        showModal(elements.joinModal);
    });

    elements.closeCreate?.addEventListener("click", () => {
        hideModal(elements.createModal);
    });

    elements.closeJoin?.addEventListener("click", () => {
        hideModal(elements.joinModal);
    });

    // Closing the waiting room only hides it. It used to also stop the timers
    // that check for the first question, so a player who closed the window
    // early would never see the game start.
    elements.closeWaiting?.addEventListener("click", () => {
        hideModal(elements.waitingModal);
    });

    elements.closeConfirmation?.addEventListener("click", () => {
        hideModal(elements.confirmationModal);
    });


    [
        elements.createModal,
        elements.joinModal,
        elements.confirmationModal,
        elements.waitingModal
    ].forEach(modal => {

        modal?.addEventListener("click", event => {

            if (event.target === modal) {
                hideModal(modal);
            }

        });

    });


    document.addEventListener("keydown", event => {

        if (event.key === "Escape") {

            [
                elements.createModal,
                elements.joinModal,
                elements.confirmationModal,
                elements.waitingModal
            ].forEach(hideModal);

        }

    });


    // Question count slider

    if (elements.questionCount) {

        elements.questionCount.max = String(MAX_QUESTIONS);

        if (Number(elements.questionCount.value) > MAX_QUESTIONS) {
            elements.questionCount.value = String(MAX_QUESTIONS);
        }

        if (elements.questionCountValue) {
            elements.questionCountValue.textContent = elements.questionCount.value;
        }

    }

    elements.questionCount?.addEventListener("input", () => {

        if (elements.questionCountValue) {
            elements.questionCountValue.textContent =
                elements.questionCount.value;
        }

    });


    // The host's name used to come from a blocking prompt() pop-up. It is now
    // a normal field at the top of the Create Game form.
    function addHostNameField() {

        const titleGroup = $("gameTitle")?.closest(".form-group");

        if (!titleGroup || $("hostName")) return;

        const group = makeElement("div", "form-group");

        const label = makeElement("label", "", "Your name");

        label.htmlFor = "hostName";

        const input = document.createElement("input");

        input.type = "text";
        input.id = "hostName";
        input.placeholder = "e.g. Dominic";
        input.maxLength = 20;
        input.autocomplete = "nickname";
        input.required = true;

        group.append(label, input);

        titleGroup.before(group);

    }


    // Create game

    elements.createForm?.addEventListener("submit", async event => {

        event.preventDefault();

        clearFormError(elements.createForm);

        const hostName = $("hostName")?.value.trim();
        const title = $("gameTitle")?.value.trim();
        const topic = $("gameTopic")?.value.trim();

        const questionCount = Number(
            elements.questionCount?.value || 5
        );

        if (!hostName || !title || !topic) {
            showFormError(elements.createForm, "Please fill in your name, a game title and a topic.");
            return;
        }

        try {

            resetGameState();

            const result = await apiRequest("/api/games", {
                method: "POST",
                body: JSON.stringify({
                    title,
                    topic,
                    question_count: questionCount
                })
            });

            currentRoomCode = result.room_code;
            totalQuestions = result.game.question_count;
            hostToken = result.host_token;

            isHost = true;

            const joined = await apiRequest(
                `/api/games/join?room_code=${encodeURIComponent(currentRoomCode)}`,
                {
                    method: "POST",
                    body: JSON.stringify({
                        player_name: hostName
                    })
                }
            );

            currentPlayerId = joined.player_id;

            saveSession();

            hideModal(elements.createModal);

            showConfirmation(
                "Your game is ready!",
                "Share this room code with your friends.",
                `ROOM CODE: ${currentRoomCode}`
            );

            if ($("confirmationIcon")) {
                $("confirmationIcon").textContent = "🎮";
            }

            if (elements.confirmationAction) {

                elements.confirmationAction.textContent =
                    "Open Waiting Room";

                elements.confirmationAction.onclick = () => {

                    hideModal(elements.confirmationModal);

                    openWaitingRoom();

                };

            }

        } catch (error) {

            showFormError(elements.createForm, error.message);

        }

    });


    // Waiting room

    async function openWaitingRoom() {

        if (elements.waitingRoomCode) {
            elements.waitingRoomCode.textContent = currentRoomCode;
        }

        showModal(elements.waitingModal);

        await refreshPlayers();

        clearInterval(playerRefreshInterval);

        playerRefreshInterval = setInterval(
            refreshPlayers,
            2000
        );

    }


    async function refreshPlayers() {

        if (!currentRoomCode) return;

        try {

            const data = await apiRequest(
                `/api/games/${currentRoomCode}/players`
            );

            if (!elements.waitingPlayers) return;

            elements.waitingPlayers.innerHTML = "";

            data.players.forEach(player => {

                const item = document.createElement("div");

                item.className = "waiting-player";

                item.innerHTML = `
                    <span>${escapeHTML(player.player_name)}</span>
                    <span>Ready</span>
                `;

                elements.waitingPlayers.appendChild(item);

            });

        } catch (error) {

            console.error("Player refresh failed:", error);

        }

    }


    // After the last question, the game now finishes by itself. Players already
    // poll the server, but the host's page does not, so it checks here.
    async function checkIfFinished() {

        if (!currentRoomCode || gameFinished) return;

        try {

            const data = await apiRequest(
                `/api/games/${currentRoomCode}/question`
            );

            if (data.status === "finished") showGameFinished();

        } catch (error) {

            // The last question has ended, so the server answers with an
            // error until the game finishes. That is expected.
            if (error.status === 404) showGameLost();

        }

    }


    function startFinishWatcher() {

        clearInterval(finishWatcherInterval);

        finishWatcherInterval = setInterval(checkIfFinished, 1500);

    }


    // Players (not the host) ask the server every second whether a new
    // question has started. Joining and resuming after a refresh both need
    // exactly this, so it lives in one place.
    function beginQuestionPolling() {

        clearInterval(questionRefreshInterval);

        questionRefreshInterval = setInterval(
            checkForActiveQuestion,
            1000
        );

        // Check immediately as well.
        checkForActiveQuestion();

    }


    // Join game

    elements.joinForm?.addEventListener("submit", async event => {

        event.preventDefault();

        clearFormError(elements.joinForm);

        const roomCode = $("joinRoomCode")?.value.trim();
        const playerName = $("playerName")?.value.trim();

        if (!roomCode || !playerName) {
            showFormError(elements.joinForm, "Enter your name and the 6-digit room code.");
            return;
        }

        try {

            resetGameState();

            const result = await apiRequest(
                `/api/games/join?room_code=${encodeURIComponent(roomCode)}`,
                {
                    method: "POST",
                    body: JSON.stringify({
                        player_name: playerName
                    })
                }
            );

            currentRoomCode = result.room_code;
            currentPlayerId = result.player_id;

            isHost = false;

            saveSession();

            hideModal(elements.joinModal);

            if (elements.startGameButton) {
                elements.startGameButton.style.display = "none";
            }

            await openWaitingRoom();

            beginQuestionPolling();

        } catch (error) {

            showFormError(elements.joinForm, error.message);

        }

    });


    // Start game (host)

    elements.startGameButton?.addEventListener("click", async () => {

        try {

            const result = await apiRequest(
                `/api/games/${currentRoomCode}/start`,
                { method: "POST", headers: hostHeaders() }
            );

            totalQuestions = result.total_questions || totalQuestions;

            currentQuestion = 1;

            clearInterval(playerRefreshInterval);

            await launchQuestion();

        } catch (error) {

            showToast(error.message);

        }

    });


    // The host launches each question

    // Returns "ok", "busy" (the server says the previous question is still
    // closing, so it is worth asking again in a moment) or "failed".
    async function launchQuestion(quiet = false) {

        if (advancingQuestion) return "busy";

        advancingQuestion = true;

        try {

            const nextQuestion = currentQuestion;

            const data = await apiRequest(
                `/api/games/${currentRoomCode}/questions/${nextQuestion}/start`,
                { method: "POST", headers: hostHeaders() }
            );

            if (data.status === "finished") {

                showGameFinished();

                return "ok";

            }

            totalQuestions = data.total_questions || totalQuestions;

            showGameplay();

            displayQuestion(data);

            return "ok";

        } catch (error) {

            if (error.status === 404) {

                showGameLost();

                return "failed";

            }

            if (error.status === 409) {

                if (!quiet) showToast(error.message);

                return "busy";

            }

            showToast(error.message);

            return "failed";

        } finally {

            advancingQuestion = false;

        }

    }


    // Display a question

    function displayQuestion(data) {

        currentQuestion = data.question_number;

        clearReveal();

        // Players never hear the game's length from the host's page, so take it
        // from the server's reply. Without this, anyone who is not the host
        // sees "Question 3 / 5" and a wrong progress bar once games stop being
        // exactly 5 questions long.
        totalQuestions = data.total_questions || totalQuestions;

        selectedOption = null;
        questionSubmitted = false;
        questionExpired = false;

        timeRemaining = Math.ceil(
            data.time_remaining_seconds ??
            data.time_limit_seconds ??
            15
        );

        $("gameQuestion").textContent = data.question;

        $("gameQuestionProgress").textContent =
            `QUESTION ${currentQuestion} / ${totalQuestions}`;

        $("gameTopicLabel").textContent = "LIVE TRIVIA";

        $("gameTimer").textContent = timeRemaining;

        $("questionProgressBar").style.width =
            `${(currentQuestion / totalQuestions) * 100}%`;

        $("gameAnswerFeedback").textContent =
            "Select your answer to continue.";

        $("submitAnswerButton").textContent = "Submit Answer";

        $("submitAnswerButton").disabled = true;

        $("submitAnswerButton").style.display = "block";

        document.querySelectorAll(".game-answer-option").forEach(button => {

            const index = Number(button.dataset.option);

            const answerText = button.querySelector(".answer-text");

            if (answerText) {
                answerText.textContent = data.options[index] || "";
            }

            button.classList.remove("selected", "disabled");

            button.disabled = false;

        });

        clearInterval(progressWatcherInterval);

        if (isHost) {

            progressWatcherInterval = setInterval(refreshAnswerProgress, 1500);

            refreshAnswerProgress();

        }

        clearInterval(questionTimer);

        questionTimer = setInterval(() => {

            timeRemaining = Math.max(0, timeRemaining - 1);

            $("gameTimer").textContent = timeRemaining;

            if (timeRemaining <= 0) {

                clearInterval(questionTimer);
                clearInterval(progressWatcherInterval);

                questionExpired = true;

                disableAnswers();

                $("gameAnswerFeedback").textContent =
                    "Time is up! Scores have been updated.";

                if (isHost) {

                    $("submitAnswerButton").textContent =
                        currentQuestion < totalQuestions
                            ? "Next Question"
                            : "View Final Results";

                    $("submitAnswerButton").disabled = false;

                } else if (!questionSubmitted) {

                    $("gameAnswerFeedback").textContent =
                        "Time is up! Waiting for the host.";

                }

                // Refresh the leaderboard after the timer ends.
                refreshLeaderboard();

                // And ask the server for the correct answer and explanation.
                loadQuestionResult(currentQuestion);

                // After the last question the game finishes by itself.
                if (isHost && currentQuestion >= totalQuestions) startFinishWatcher();

            }

        }, 1000);

        startLeaderboardUpdates();

    }


    // Answer selection

    document.querySelectorAll(".game-answer-option").forEach(button => {

        button.addEventListener("click", () => {

            if (questionSubmitted || questionExpired) return;

            selectedOption = Number(button.dataset.option);

            document.querySelectorAll(".game-answer-option")
                .forEach(option => {
                    option.classList.remove("selected");
                });

            button.classList.add("selected");

            $("submitAnswerButton").disabled = false;

        });

    });


    // Submit an answer, or (for the host) move to the next question

    $("submitAnswerButton")?.addEventListener("click", async () => {

        if (questionExpired && isHost) {

            if (advancingQuestion) return;

            const previousQuestion = currentQuestion;

            currentQuestion++;

            // The server may still be closing the question that just ended.
            // Ask again a few times, a moment apart, instead of failing the
            // host's click.
            let outcome = "busy";

            for (let attempt = 0; attempt < 4 && outcome === "busy"; attempt++) {

                if (attempt > 0) {
                    await new Promise(resolve => setTimeout(resolve, 700));
                }

                outcome = await launchQuestion(attempt < 3);

            }

            // A failed attempt must not leave the counter one step ahead of the
            // server. Before this, a single failed click made every later click
            // ask for the wrong question, and only a refresh fixed it.
            if (outcome !== "ok") currentQuestion = previousQuestion;

            return;

        }

        if (questionSubmitted || questionExpired) return;

        if (selectedOption === null) return;

        try {

            await apiRequest(
                `/api/games/${currentRoomCode}/answer`,
                {
                    method: "POST",
                    body: JSON.stringify({
                        player_id: currentPlayerId,
                        question_number: currentQuestion,
                        selected_option: selectedOption
                    })
                }
            );

            questionSubmitted = true;

            disableAnswers();

            $("gameAnswerFeedback").textContent =
                "Answer received! Your score will be revealed when time runs out.";

            $("submitAnswerButton").textContent =
                "Answer Submitted";

            $("submitAnswerButton").disabled = true;

            // Do not display points or correctness before the timer ends.

        } catch (error) {

            showToast(error.message);

            $("submitAnswerButton").disabled = true;

        }

    });


    function disableAnswers() {

        document.querySelectorAll(".game-answer-option").forEach(button => {

            button.disabled = true;

            button.classList.add("disabled");

        });

    }


    // Debug badge. It only appears when the address ends in ?debug, so players
    // never see it. It keeps a short history of CHANGES in the server's reply
    // (not every second), because a stuck page is explained by what happened
    // while a question was open, and the latest reply alone hides that.
    const debugMode = window.location.search.includes("debug");

    const pollBadge = makeElement("pre");

    pollBadge.style.cssText =
        "position:fixed;bottom:8px;left:8px;z-index:99999;margin:0;" +
        "padding:6px 10px;background:rgba(0,0,0,.85);color:#0f0;" +
        "font:11px/1.35 monospace;border-radius:6px;max-width:92vw;" +
        "pointer-events:none;white-space:pre-wrap;";

    if (debugMode) document.body.appendChild(pollBadge);

    let pollCount = 0;
    let lastOutcome = "";
    const pollHistory = [];

    function reportPoll(outcome) {

        pollCount++;

        if (!debugMode) return;

        if (outcome !== lastOutcome) {

            lastOutcome = outcome;

            pollHistory.push(`${new Date().toLocaleTimeString()}  ${outcome}`);

            if (pollHistory.length > 10) pollHistory.shift();

        }

        pollBadge.textContent =
            `polls: ${pollCount} | page q=${currentQuestion} | host=${isHost}\n` +
            pollHistory.join("\n");

    }


    // Players ask the server every second what is happening

    async function checkForActiveQuestion() {

        if (!currentRoomCode || gameFinished) return;

        // If a player's page ever reports host=true, it wrongly believes it is
        // the host and skips all question checks.
        if (isHost) {
            reportPoll("skipped: page thinks it is the host");
            return;
        }

        try {

            const data = await apiRequest(
                `/api/games/${currentRoomCode}/question`
            );

            // The server reports "finished" once the host opens the final
            // results. Without this branch players only ever got a "game is
            // not playing" error and stayed on the last question.
            if (data.status === "finished") {

                reportPoll("200 game finished");

                showGameFinished();

                return;

            }

            reportPoll(`200 server has q${data.question_number}`);

            if (data.question_number > currentQuestion) {

                showGameplay();

                displayQuestion(data);

                setAnswerProgress(data);

            } else if (data.question_number === currentQuestion && !questionExpired) {

                setAnswerProgress(data);

                // A phone that slept or lagged would otherwise keep showing
                // seconds that no longer exist. The server's clock is the real
                // one, so adopt it whenever the two drift apart by 2 seconds
                // or more (smaller gaps are just normal network delay).
                const serverSeconds = Math.ceil(
                    data.time_remaining_seconds ?? timeRemaining
                );

                if (Math.abs(serverSeconds - timeRemaining) >= 2) {

                    timeRemaining = serverSeconds;

                    $("gameTimer").textContent = timeRemaining;

                }

            }

        } catch (error) {

            // A 404 means the server no longer has this game at all.
            if (error.status === 404) {

                showGameLost();

                return;

            }

            // Between questions the server replies with an error, which is
            // normal. This catch also hides real JavaScript errors thrown
            // while drawing a question, so the message is recorded instead of
            // being swallowed silently (a JS error has no HTTP status).
            reportPoll(`${error.status || "JS error"}: ${error.message}`);

        }

    }


    // The screen shown between two questions, after the last one has ended and
    // before the next one starts. A page that is refreshed at this moment has
    // no question to draw, but the host still needs the Next button.
    function showBetweenQuestions() {

        questionExpired = true;
        questionSubmitted = false;

        clearInterval(questionTimer);

        $("gameQuestionProgress").textContent =
            `QUESTION ${currentQuestion} / ${totalQuestions}`;

        $("questionProgressBar").style.width =
            `${(currentQuestion / totalQuestions) * 100}%`;

        $("gameTopicLabel").textContent = "LIVE TRIVIA";

        $("gameQuestion").textContent = isHost
            ? "That question has ended. Start the next one when everyone is ready."
            : "That question has ended. Waiting for the host to start the next one.";

        $("gameTimer").textContent = "0";

        $("gameAnswerFeedback").textContent = "Scores have been updated.";

        document.querySelectorAll(".game-answer-option").forEach(button => {

            const answerText = button.querySelector(".answer-text");

            if (answerText) answerText.textContent = "";

            button.classList.remove("selected");

        });

        disableAnswers();

        const action = $("submitAnswerButton");

        if (isHost) {

            action.textContent = currentQuestion < totalQuestions
                ? "Next Question"
                : "View Final Results";

            action.disabled = false;

            action.style.display = "block";

        } else {

            action.style.display = "none";

        }

        startLeaderboardUpdates();

        // The question has ended, so the answer can be shown even though this
        // page was refreshed and no longer remembers the question.
        loadQuestionResult(currentQuestion);

        if (isHost && currentQuestion >= totalQuestions) startFinishWatcher();

    }


    // After a refresh, put back the choice the player had already made, so they
    // see it locked in and cannot try to answer the same question twice.
    function applyRestoredAnswer(option) {

        selectedOption = option;
        questionSubmitted = true;

        document.querySelectorAll(".game-answer-option").forEach(button => {

            if (Number(button.dataset.option) === option) {
                button.classList.add("selected");
            }

        });

        disableAnswers();

        $("gameAnswerFeedback").textContent =
            "Answer received! Your score will be revealed when time runs out.";

        $("submitAnswerButton").textContent = "Answer Submitted";

        $("submitAnswerButton").disabled = true;

    }


    // Runs when the page loads. If this tab was in a game, ask the server where
    // that game is now and carry on from the right screen.
    async function resumeSession() {

        const saved = readSession();

        if (!saved) return;

        showToast("Reconnecting to your game…", "info");

        let state;

        try {

            state = await apiRequest(
                `/api/games/${encodeURIComponent(saved.roomCode)}/state` +
                `?player_id=${encodeURIComponent(saved.playerId)}`
            );

        } catch (error) {

            hideToast();

            // An HTTP error means the server answered and said the game or the
            // player is gone, so the saved session is useless. No status means
            // the server could not be reached at all (for example it is still
            // waking up), so the session is kept for the next refresh.
            if (error.status) {

                clearSession();

                showToast("Your last game is no longer available.");

            } else {

                showToast("Could not reach the server. Refresh to try again.");

            }

            return;

        }

        hideToast();

        currentRoomCode = saved.roomCode;
        currentPlayerId = saved.playerId;
        isHost = Boolean(saved.isHost);
        hostToken = saved.hostToken || null;
        totalQuestions = state.total_questions || totalQuestions;

        if (state.status === "finished") {

            await showGameFinished();

            return;

        }

        if (state.status === "waiting") {

            if (elements.startGameButton) {
                elements.startGameButton.style.display = isHost ? "" : "none";
            }

            await openWaitingRoom();

            if (!isHost) beginQuestionPolling();

            return;

        }

        // The game is running. Question 1 may not have been launched yet if the
        // refresh landed in the instant after the host pressed Start.
        if (state.active_question_number === null) {

            if (isHost) {

                currentQuestion = 1;

                await launchQuestion();

            } else {

                await openWaitingRoom();

                beginQuestionPolling();

            }

            return;

        }

        currentQuestion = state.active_question_number;

        showGameplay();

        try {

            const data = await apiRequest(
                `/api/games/${currentRoomCode}/question`
            );

            if (data.status === "finished") {

                await showGameFinished();

                return;

            }

            displayQuestion(data);

            setAnswerProgress(data);

            if (state.selected_option !== null) {
                applyRestoredAnswer(state.selected_option);
            }

        } catch (error) {

            if (error.status === 410) {

                // The question has already ended: show the between-questions
                // screen, where the host gets the Next button back.
                showBetweenQuestions();

            } else {

                showToast(error.message);

            }

        }

        if (!isHost) beginQuestionPolling();

    }


    // When a phone comes back from another app, its timers may have paused for
    // a while. Ask the server straight away what is going on, instead of
    // waiting for the next tick to notice.
    async function resyncAfterReturn() {

        if (!elements.gameplayScreen?.classList.contains("active")) return;

        if (isHost) {

            try {

                const data = await apiRequest(
                    `/api/games/${currentRoomCode}/question`
                );

                if (data.question_number === currentQuestion && !questionExpired) {
                    timeRemaining = Math.ceil(
                        data.time_remaining_seconds ?? timeRemaining
                    );
                }

            } catch (error) {

                // The question ended while the page was asleep. Setting the
                // clock to 0 makes the next tick show the Next button.
                if (error.status === 410 && !questionExpired) {
                    timeRemaining = 0;
                }

            }

        } else {

            checkForActiveQuestion();

        }

        refreshLeaderboard();

    }


    document.addEventListener("visibilitychange", () => {

        if (document.hidden || !currentRoomCode || gameFinished) return;

        resyncAfterReturn();

    });


    // Leaderboard

    function startLeaderboardUpdates() {

        clearInterval(leaderboardInterval);

        refreshLeaderboard();

        leaderboardInterval = setInterval(
            refreshLeaderboard,
            2000
        );

    }


    async function refreshLeaderboard() {

        if (!currentRoomCode) return;

        try {

            const data = await apiRequest(
                `/api/games/${currentRoomCode}/leaderboard`
            );

            const leaderboard = $("gameLeaderboard");

            if (!leaderboard) return;

            leaderboard.innerHTML = "";

            data.leaderboard.forEach((player, index) => {

                const item = document.createElement("div");

                item.className = "leaderboard-player";

                item.innerHTML = `
                    <span>
                        ${index + 1}. ${escapeHTML(player.player_name)}
                    </span>
                    <strong>${player.score} pts</strong>
                `;

                leaderboard.appendChild(item);

                // Update this player's displayed score only
                // from the published leaderboard snapshot.
                if (player.player_id === currentPlayerId) {

                    $("gamePlayerScore").textContent = player.score;

                    $("gamePlayerStreak").textContent =
                        player.current_streak;

                }

            });

        } catch (error) {

            console.error("Leaderboard update failed:", error);

        }

    }


    // Inviting friends

    function getInviteLink() {

        return `${window.location.origin}/?code=${currentRoomCode}`;

    }


    // navigator.clipboard only exists on secure pages (https or localhost). The
    // fallback covers someone testing over plain http on a local network.
    async function copyText(text) {

        try {

            await navigator.clipboard.writeText(text);

            return true;

        } catch (error) {

            const box = document.createElement("textarea");

            box.value = text;

            box.style.position = "fixed";
            box.style.opacity = "0";

            document.body.appendChild(box);

            box.select();

            let copied = false;

            try {
                copied = document.execCommand("copy");
            } catch (copyError) {
                copied = false;
            }

            box.remove();

            return copied;

        }

    }


    function makeInviteButton(label, onClick) {

        const button = makeElement("button", "button button-outline", label);

        button.type = "button";

        button.addEventListener("click", async () => {

            const result = await onClick();

            // Brief confirmation on the button itself, then back to normal.
            if (result === true) {

                button.textContent = "Copied ✓";

                setTimeout(() => { button.textContent = label; }, 1600);

            } else if (result === false) {

                showToast("Could not copy. Select the code and copy it by hand.");

            }

        });

        return button;

    }


    // Three ways to get friends in: copy the code, copy a link that opens the
    // join form with the code already filled in, or send that link on WhatsApp.
    function addInviteButtons() {

        const display = document.querySelector("#waitingRoomModal .room-code-display");

        if (!display || document.querySelector(".invite-actions")) return;

        const row = makeElement("div", "invite-actions");

        row.append(
            makeInviteButton("Copy code", () => copyText(currentRoomCode)),
            makeInviteButton("Copy invite link", () => copyText(getInviteLink())),
            makeInviteButton("Share on WhatsApp", () => {

                const message =
                    `Join my PlayGo trivia game! Room code: ${currentRoomCode}\n` +
                    getInviteLink();

                window.open(
                    `https://wa.me/?text=${encodeURIComponent(message)}`,
                    "_blank",
                    "noopener"
                );

                return null;

            })
        );

        display.after(row);

    }


    // Opening an invite link (/?code=123456) shows the join form with the code
    // already typed in. A tab that is already in a game resumes it instead.
    function applyInviteLink() {

        if (readSession()) return;

        const code = new URLSearchParams(window.location.search).get("code");

        if (!code || !/^\d{6}$/.test(code)) return;

        const codeField = $("joinRoomCode");

        if (!codeField) return;

        codeField.value = code;

        showModal(elements.joinModal);

        $("playerName")?.focus();

    }


    // Startup: add the extra form pieces and the error boxes

    injectStyles();

    addHostNameField();

    addErrorBox(elements.createForm);

    addErrorBox(elements.joinForm);

    ensureExplanationBox();

    ensureAnswerProgress();

    addInviteButtons();

    applyInviteLink();

    resumeSession();

    console.log("PlayGo initialized successfully.");

});
