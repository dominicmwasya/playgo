document.addEventListener("DOMContentLoaded", () => {

    // PLAYGO - APPLICATION CONTROLLER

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

    let currentRoomCode = null;
    let currentPlayerId = null;
    let currentPlayerName = null;

    let isHost = false;

    let currentQuestion = 0;
    let totalQuestions = 5;

    let selectedOption = null;
    let questionSubmitted = false;
    let questionExpired = false;
    let advancingQuestion = false;

    let timeRemaining = 15;

    let questionTimer = null;
    let playerRefreshInterval = null;
    let questionRefreshInterval = null;
    let leaderboardInterval = null;


    // API HELPERS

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
            const error = new Error(
                data.detail || data.message || "Something went wrong."
            );

            // Keeping the HTTP status lets the debug badge tell a 410 from a 400.
            error.status = response.status;

            throw error;
        }

        return data;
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


    // FULL-SCREEN GAMEPLAY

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


    // MODAL CONTROLS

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

    elements.closeWaiting?.addEventListener("click", () => {
        hideModal(elements.waitingModal);
        clearInterval(playerRefreshInterval);
        clearInterval(questionRefreshInterval);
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


    // QUESTION COUNT SLIDER

    elements.questionCount?.addEventListener("input", () => {

        if (elements.questionCountValue) {
            elements.questionCountValue.textContent =
                elements.questionCount.value;
        }

    });


    // CREATE GAME

    elements.createForm?.addEventListener("submit", async event => {

        event.preventDefault();

        const title = $("gameTitle")?.value.trim();
        const topic = $("gameTopic")?.value.trim();
        const difficulty = $("gameDifficulty")?.value;

        const questionCount = Number(
            elements.questionCount?.value || 5
        );

        if (!title || !topic) {
            alert("Please complete all game details.");
            return;
        }

        try {

            const result = await apiRequest("/api/games", {
                method: "POST",
                body: JSON.stringify({
                    title,
                    topic,
                    difficulty,
                    question_count: questionCount
                })
            });

            currentRoomCode = result.room_code;
            totalQuestions = result.game.question_count;

            isHost = true;

            currentPlayerName =
                prompt("Enter your player name:", "Host")?.trim() || "Host";

            const joined = await apiRequest(
                `/api/games/join?room_code=${encodeURIComponent(currentRoomCode)}`,
                {
                    method: "POST",
                    body: JSON.stringify({
                        player_name: currentPlayerName
                    })
                }
            );

            currentPlayerId = joined.player_id;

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

            alert(error.message);

        }

    });


    // WAITING ROOM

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


    // JOIN GAME

    elements.joinForm?.addEventListener("submit", async event => {

        event.preventDefault();

        const roomInput =
            $("roomCode") ||
            $("joinRoomCode") ||
            $("gameRoomCode");

        const nameInput =
            $("playerName") ||
            $("joinPlayerName") ||
            $("player_name");

        const roomCode = roomInput?.value.trim();
        const playerName = nameInput?.value.trim();

        if (!roomCode || !playerName) {
            alert("Enter your room code and player name.");
            return;
        }

        try {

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
            currentPlayerName = playerName;

            isHost = false;

            currentQuestion = 0;

            hideModal(elements.joinModal);

            if (elements.startGameButton) {
                elements.startGameButton.style.display = "none";
            }

            await openWaitingRoom();

            // Player list and question polling are independent.
            clearInterval(playerRefreshInterval);
            clearInterval(questionRefreshInterval);

            playerRefreshInterval = setInterval(
                refreshPlayers,
                3000
            );

            questionRefreshInterval = setInterval(
                checkForActiveQuestion,
                1000
            );

            // Check immediately as well.
            checkForActiveQuestion();

        } catch (error) {

            alert(error.message);

        }

    });


    // START GAME - HOST

    elements.startGameButton?.addEventListener("click", async () => {

        try {

            const result = await apiRequest(
                `/api/games/${currentRoomCode}/start`,
                { method: "POST" }
            );

            totalQuestions = result.total_questions || totalQuestions;

            currentQuestion = 1;

            clearInterval(playerRefreshInterval);

            await launchQuestion();

        } catch (error) {

            alert(error.message);

        }

    });


    // HOST LAUNCHES A QUESTION

    async function launchQuestion() {

        if (advancingQuestion) return;

        advancingQuestion = true;

        try {

            const nextQuestion = currentQuestion;

            const data = await apiRequest(
                `/api/games/${currentRoomCode}/questions/${nextQuestion}/start`,
                { method: "POST" }
            );

            if (data.status === "finished") {

                showGameFinished();

                return;

            }

            totalQuestions = data.total_questions || totalQuestions;

            showGameplay();

            displayQuestion(data);

        } catch (error) {

            alert(error.message);

        } finally {

            advancingQuestion = false;

        }

    }


    // DISPLAY QUESTION

    function displayQuestion(data) {

        currentQuestion = data.question_number;
        // Players never hear the game's length from the host's page, so take
        // it from the server's reply. Without this, anyone who is not the host
        // sees "Question 3 / 5" and a wrong progress bar once games stop
        // being exactly 5 questions long.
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

        clearInterval(questionTimer);

        questionTimer = setInterval(() => {

            timeRemaining = Math.max(0, timeRemaining - 1);

            $("gameTimer").textContent = timeRemaining;

            if (timeRemaining <= 0) {

                clearInterval(questionTimer);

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

            }

        }, 1000);

        startLeaderboardUpdates();

    }


    // ANSWER SELECTION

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


    // SUBMIT ANSWER / NEXT QUESTION

    $("submitAnswerButton")?.addEventListener("click", async () => {

        if (questionExpired && isHost) {

            if (advancingQuestion) return;

            currentQuestion++;

            await launchQuestion();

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

            $("gameAnswerFeedback").textContent = error.message;

            $("submitAnswerButton").disabled = true;

        }

    });


    function disableAnswers() {

        document.querySelectorAll(".game-answer-option").forEach(button => {

            button.disabled = true;

            button.classList.add("disabled");

        });

    }


    // SECOND PLAYER - QUESTION SYNCHRONISATION

    // A debug badge showing what the question poll has been seeing. It keeps a
    // short history of CHANGES in the server's reply (not every second), because
    // a stuck page is only explained by what happened while the question was
    // open, and a badge that shows just the latest reply hides exactly that.
    const pollBadge = document.createElement("pre");

    pollBadge.style.cssText =
        "position:fixed;bottom:8px;left:8px;z-index:99999;margin:0;" +
        "padding:6px 10px;background:rgba(0,0,0,.85);color:#0f0;" +
        "font:11px/1.35 monospace;border-radius:6px;max-width:92vw;" +
        "pointer-events:none;white-space:pre-wrap;";

    if (location.search.includes("debug")) {
        document.body.appendChild(pollBadge);
    }

    let pollCount = 0;
    let lastOutcome = "";
    const pollHistory = [];

    function reportPoll(outcome) {

        pollCount++;

        if (outcome !== lastOutcome) {

            lastOutcome = outcome;

            pollHistory.push(`${new Date().toLocaleTimeString()}  ${outcome}`);

            if (pollHistory.length > 10) pollHistory.shift();

        }

        pollBadge.textContent =
            `polls: ${pollCount} | page q=${currentQuestion} | host=${isHost}\n` +
            pollHistory.join("\n");

    }


    async function checkForActiveQuestion() {

        if (!currentRoomCode) return;

        // If the second player's page ever reports host=true, it wrongly
        // believes it is the host and skips all question checks.
        if (isHost) {
            reportPoll("skipped: page thinks it is the host");
            return;
        }

        try {

            const data = await apiRequest(
                `/api/games/${currentRoomCode}/question`
            );

            reportPoll(`200 server has q${data.question_number}`);

            if (data.question_number > currentQuestion) {

                showGameplay();

                displayQuestion(data);

            }

        } catch (error) {

            // Between questions the server replies with an error, which is
            // normal. This catch also hides real JavaScript errors thrown
            // while drawing a question, so the message is recorded instead of
            // being swallowed silently (a JS error has no HTTP status).
            reportPoll(`${error.status || "JS error"}: ${error.message}`);

        }

    }


    // LEADERBOARD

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


    // GAME FINISHED

    function showGameFinished() {

        stopIntervals();

        showGameplay();

        $("gameQuestionProgress").textContent = "GAME COMPLETED";

        $("gameQuestion").textContent =
            "Congratulations! You have completed the game.";

        $("gameAnswerGrid").innerHTML = "";

        $("gameAnswerFeedback").textContent =
            "Check the final leaderboard to see the results.";

        $("submitAnswerButton").style.display = "none";

        $("gameTimer").textContent = "0";

        refreshLeaderboard();

    }


    console.log("PlayGo initialized successfully.");

});