
import asyncio
import math
import os
import secrets
import string
import time

from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from kenya_questions import pick_questions


# ==================================================
# APPLICATION SETUP
# ==================================================

app = FastAPI(
    title="PlayGo API",
    description="AI-powered multiplayer trivia game",
    version="1.2.0"
)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
async def home():
    return FileResponse(STATIC_DIR / "index.html")


# ==================================================
# GAME SETTINGS
# ==================================================

# The environment variable lets a test run use short questions (for example
# QUESTION_DURATION=5) without editing the code. On Render nothing is set, so
# real games always use the default of 15 seconds.
QUESTION_DURATION = int(os.getenv("QUESTION_DURATION", "15"))

# After the last question ends, players get this many seconds to read the
# answer, and then the game finishes by itself and everyone sees the results.
# The host's "View Final Results" button still works as a way to skip the wait.
FINAL_REVEAL_SECONDS = int(os.getenv("FINAL_REVEAL_SECONDS", "8"))

BASE_MINIMUM_POINTS = 500
BASE_MAXIMUM_POINTS = 1000

STREAK_BONUS = 50
MAX_STREAK_BONUS = 250


# ==================================================
# DATA MODELS
# ==================================================

class GameCreate(BaseModel):
    title: str
    topic: str
    difficulty: str = "medium"
    question_count: int = Field(ge=5, le=50)


class PlayerJoin(BaseModel):
    player_name: str = Field(min_length=1, max_length=30)


class AnswerSubmit(BaseModel):
    player_id: str
    question_number: int
    selected_option: int = Field(ge=0, le=3)


# ==================================================
# IN-MEMORY STORAGE
# ==================================================

games = {}
players = {}


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def generate_room_code():
    return "".join(
        secrets.choice(string.digits)
        for _ in range(6)
    )


def get_game_or_404(room_code):
    game = games.get(room_code)

    if not game:
        raise HTTPException(status_code=404, detail="Game room not found.")

    return game


def get_player_or_404(player_id):
    player = players.get(player_id)

    if not player:
        raise HTTPException(status_code=404, detail="Player not found.")

    return player


def require_host(game, supplied_token):

    # compare_digest takes the same time however many characters match, so
    # the token cannot be guessed one character at a time by timing replies.
    # Encoding to bytes also stops a header with unusual characters from
    # crashing the comparison.
    expected = game.get("host_token")

    if (
        not expected
        or not supplied_token
        or not secrets.compare_digest(
            supplied_token.encode(), expected.encode()
        )
    ):
        raise HTTPException(
            status_code=403,
            detail="Only the host can do that."
        )


def get_room_player_ids(room_code):
    return [
        player_id
        for player_id, player in players.items()
        if player["room_code"] == room_code
    ]


def calculate_points(response_time):
    elapsed = min(max(response_time, 0), QUESTION_DURATION)

    score_range = BASE_MAXIMUM_POINTS - BASE_MINIMUM_POINTS

    points = BASE_MAXIMUM_POINTS - (
        score_range * elapsed / QUESTION_DURATION
    )

    return round(points)


def get_player_statistics(player):
    answers = player["answers"]

    total_counted = len(answers)

    correct_answers = sum(
        1 for answer in answers.values()
        if answer["is_correct"]
    )

    unanswered_questions = sum(
        1 for answer in answers.values()
        if answer.get("timed_out", False)
    )

    answered_questions = total_counted - unanswered_questions

    accuracy = (
        round((correct_answers / total_counted) * 100, 2)
        if total_counted else 0
    )

    response_times = [
        answer["response_time_seconds"]
        for answer in answers.values()
        if not answer.get("timed_out", False)
    ]

    average_response_time = (
        round(sum(response_times) / len(response_times), 2)
        if response_times else 0
    )

    return {
        "questions_counted": total_counted,
        "answered_questions": answered_questions,
        "unanswered_questions": unanswered_questions,
        "correct_answers": correct_answers,
        "accuracy": accuracy,
        "average_response_time": average_response_time,
        "current_streak": player["current_streak"],
        "best_streak": player["best_streak"]
    }


def build_leaderboard(room_code):
    leaderboard = []

    for player_id in get_room_player_ids(room_code):
        player = players[player_id]

        leaderboard.append({
            "player_id": player_id,
            "player_name": player["player_name"],
            "score": player["score"],
            **get_player_statistics(player)
        })

    leaderboard.sort(
        key=lambda player: (
            -player["score"],
            -player["accuracy"],
            player["player_name"].lower()
        )
    )

    for position, player in enumerate(leaderboard, start=1):
        player["position"] = position

    return leaderboard


def update_leaderboard_snapshot(room_code):
    game = games.get(room_code)

    if game:
        game["leaderboard_snapshot"] = build_leaderboard(room_code)


# ==================================================
# SCORE ANSWERS AFTER THE TIMER EXPIRES
# ==================================================

def close_question(room_code, question_number):

    game = games.get(room_code)

    if not game:
        return

    question_key = str(question_number)

    if question_key in game["closed_questions"]:
        return

    question = game["questions"][question_number - 1]

    for player_id in get_room_player_ids(room_code):

        player = players[player_id]

        pending = player["pending_answers"].pop(
            question_key,
            None
        )

        if pending is None:

            player["answers"][question_key] = {
                "selected_option": None,
                "is_correct": False,
                "points_awarded": 0,
                "response_time_seconds": QUESTION_DURATION,
                "timed_out": True
            }

            player["current_streak"] = 0

            continue

        is_correct = (
            pending["selected_option"] == question["correct_answer"]
        )

        points_awarded = 0
        streak_bonus = 0

        if is_correct:

            base_points = calculate_points(
                pending["response_time_seconds"]
            )

            player["current_streak"] += 1

            player["best_streak"] = max(
                player["best_streak"],
                player["current_streak"]
            )

            streak_bonus = min(
                max(player["current_streak"] - 1, 0) * STREAK_BONUS,
                MAX_STREAK_BONUS
            )

            points_awarded = base_points + streak_bonus

            player["score"] += points_awarded

        else:
            player["current_streak"] = 0

        player["answers"][question_key] = {
            "selected_option": pending["selected_option"],
            "is_correct": is_correct,
            "points_awarded": points_awarded,
            "streak_bonus": streak_bonus,
            "response_time_seconds": pending["response_time_seconds"],
            "timed_out": False
        }

    game["closed_questions"].add(question_key)

    # Publish scores only after ALL players have been scored.
    update_leaderboard_snapshot(room_code)


# ==================================================
# AUTOMATIC QUESTION TIMEOUT
# ==================================================

async def expire_question(room_code, question_number, started_at):

    await asyncio.sleep(QUESTION_DURATION)

    game = games.get(room_code)

    if not game or game["status"] != "playing":
        return

    if game["active_question_number"] != question_number:
        return

    current_start = game["question_start_times"].get(
        str(question_number)
    )

    if current_start != started_at:
        return

    close_question(room_code, question_number)


# ==================================================
# CREATE GAME
# ==================================================

@app.post("/api/games")
async def create_game(game: GameCreate):

    room_code = generate_room_code()

    while room_code in games:
        room_code = generate_room_code()

    games[room_code] = {
        "title": game.title,
        "topic": game.topic,
        "difficulty": game.difficulty,
        "question_count": game.question_count,
        "status": "waiting",
        "questions": [],
        "current_question_index": 0,
        "active_question_number": None,
        "question_start_times": {},
        "closed_questions": set(),
        "leaderboard_snapshot": [],

        # A secret that only the page that created the game receives. The
        # actions that control the game (start, next question) demand it, so
        # a player who learns the room code still cannot run the game.
        "host_token": secrets.token_urlsafe(16)
    }

    return {
        "message": "Game room created successfully!",
        "room_code": room_code,
        "host_token": games[room_code]["host_token"],
        "game": {
            "title": game.title,
            "topic": game.topic,
            "difficulty": game.difficulty,
            "question_count": game.question_count,
            "status": "waiting"
        }
    }


# ==================================================
# JOIN GAME
# ==================================================

@app.post("/api/games/join")
async def join_game(join_data: PlayerJoin, room_code: str):

    game = get_game_or_404(room_code)

    if game["status"] != "waiting":
        raise HTTPException(
            status_code=400,
            detail="This game has already started."
        )

    player_id = secrets.token_urlsafe(16)

    players[player_id] = {
        "player_id": player_id,
        "player_name": join_data.player_name,
        "room_code": room_code,
        "score": 0,
        "current_streak": 0,
        "best_streak": 0,
        "answers": {},
        "pending_answers": {}
    }

    return {
        "message": "Player joined successfully!",
        "player_id": player_id,
        "player_name": join_data.player_name,
        "room_code": room_code
    }


# ==================================================
# GET ROOM PLAYERS
# ==================================================

@app.get("/api/games/{room_code}/players")
async def get_room_players(room_code: str):

    get_game_or_404(room_code)

    room_players = []

    for player_id in get_room_player_ids(room_code):

        player = players[player_id]

        room_players.append({
            "player_id": player_id,
            "player_name": player["player_name"],
            "score": player["score"]
        })

    return {
        "room_code": room_code,
        "players": room_players,
        "player_count": len(room_players)
    }


# ==================================================
# START GAME
# ==================================================

@app.post("/api/games/{room_code}/start")
async def start_game(
    room_code: str,
    x_host_token: str | None = Header(default=None)
):

    game = get_game_or_404(room_code)

    require_host(game, x_host_token)

    if game["status"] != "waiting":
        raise HTTPException(
            status_code=400,
            detail="This game has already started."
        )

    if not get_room_player_ids(room_code):
        raise HTTPException(
            status_code=400,
            detail="At least one player must join before starting."
        )

    # Questions are chosen when the host presses Start, not when the game is
    # created, so the host never sees them before the players do. The bank
    # holds 20 questions per topic, so a larger request is trimmed to 20 and
    # the real total is sent back to the browser below.
    matched_topic, game["questions"] = pick_questions(
        game["topic"],
        game["question_count"]
    )

    print(f"Game {room_code}: topic {game['topic']!r} -> {matched_topic or 'mixed bank'}")

    game["status"] = "playing"
    game["current_question_index"] = 0
    game["active_question_number"] = None

    update_leaderboard_snapshot(room_code)

    return {
        "message": "Game started successfully!",
        "room_code": room_code,
        "status": "playing",
        "total_questions": len(game["questions"]),
        "next_action": "The host must start question 1."
    }


# ==================================================
# HOST STARTS A QUESTION
# ==================================================

@app.post("/api/games/{room_code}/questions/{question_number}/start")
async def start_question(
    room_code: str,
    question_number: int,
    x_host_token: str | None = Header(default=None)
):

    game = get_game_or_404(room_code)

    require_host(game, x_host_token)

    finish_game_if_due(room_code, game)

    # The game may already have finished on its own a moment before the host
    # pressed "View Final Results". That is not an error; just confirm it.
    if game["status"] == "finished":
        return {
            "message": "Game completed!",
            "status": "finished",
            "room_code": room_code
        }

    if game["status"] != "playing":
        raise HTTPException(
            status_code=400,
            detail="The game is not currently playing."
        )

    if question_number > len(game["questions"]):

        if game["active_question_number"] is not None:
            previous_key = str(game["active_question_number"])

            if previous_key not in game["closed_questions"]:
                raise HTTPException(
                    status_code=409,
                    detail="The previous question is still active."
                )

        game["status"] = "finished"

        return {
            "message": "Game completed!",
            "status": "finished",
            "room_code": room_code
        }

    if question_number < 1:
        raise HTTPException(
            status_code=404,
            detail="Question not found."
        )

    expected_question = game["current_question_index"] + 1

    if question_number != expected_question:
        raise HTTPException(
            status_code=400,
            detail=f"The next question should be question {expected_question}."
        )

    previous_question = game["active_question_number"]

    if previous_question is not None:
        if str(previous_question) not in game["closed_questions"]:
            raise HTTPException(
                status_code=409,
                detail="The previous question is still active. Wait for the timer to finish."
            )

    started_at = time.monotonic()

    game["current_question_index"] = question_number
    game["active_question_number"] = question_number

    game["question_start_times"][str(question_number)] = started_at

    question = game["questions"][question_number - 1]

    asyncio.create_task(
        expire_question(room_code, question_number, started_at)
    )

    return {
        "message": f"Question {question_number} started!",
        "room_code": room_code,
        "question_number": question_number,
        "total_questions": len(game["questions"]),
        "question": question["question"],
        "options": question["options"],
        "time_limit_seconds": QUESTION_DURATION,
        "time_remaining_seconds": QUESTION_DURATION
    }


# ==================================================
# GET ACTIVE QUESTION
# ==================================================

@app.get("/api/games/{room_code}/question")
async def get_question(room_code: str):

    game = get_game_or_404(room_code)

    finish_game_if_due(room_code, game)

    # Once the host has opened the final results the game is finished. Players
    # poll this endpoint, so it has to say so; otherwise they get a "game is
    # not playing" error forever and never see the results.
    if game["status"] == "finished":
        return {
            "status": "finished",
            "room_code": room_code,
            "total_questions": len(game["questions"])
        }

    if game["status"] != "playing":
        raise HTTPException(
            status_code=400,
            detail="The game is not currently playing."
        )

    question_number = game["active_question_number"]

    if question_number is None:
        raise HTTPException(
            status_code=409,
            detail="The host has not started the first question yet."
        )

    question_key = str(question_number)

    if question_key in game["closed_questions"]:
        raise HTTPException(
            status_code=410,
            detail="This question has ended."
        )

    started_at = game["question_start_times"][question_key]
    elapsed = time.monotonic() - started_at

    if elapsed >= QUESTION_DURATION:

        close_question(room_code, question_number)

        raise HTTPException(
            status_code=410,
            detail="Time is up. This question has ended."
        )

    question = game["questions"][question_number - 1]

    remaining = max(
        0,
        math.ceil(QUESTION_DURATION - elapsed)
    )

    # How many players have locked in an answer. Only a count is sent, never
    # who answered what, so it cannot be used to copy someone's choice.
    room_player_ids = get_room_player_ids(room_code)

    answered_count = sum(
        1
        for player_id in room_player_ids
        if question_key in players[player_id]["pending_answers"]
    )

    return {
        "room_code": room_code,
        "question_number": question_number,
        "total_questions": len(game["questions"]),
        "question": question["question"],
        "options": question["options"],
        "time_limit_seconds": QUESTION_DURATION,
        "time_remaining_seconds": remaining,
        "answered_count": answered_count,
        "player_count": len(room_player_ids)
    }


# ==================================================
# SUBMIT ANSWER
# ==================================================

@app.post("/api/games/{room_code}/answer")
async def submit_answer(room_code: str, answer: AnswerSubmit):

    game = get_game_or_404(room_code)

    if game["status"] != "playing":
        raise HTTPException(
            status_code=400,
            detail="The game is not currently playing."
        )

    player = get_player_or_404(answer.player_id)

    if player["room_code"] != room_code:
        raise HTTPException(
            status_code=403,
            detail="This player does not belong to this game."
        )

    question_number = answer.question_number

    if question_number != game["active_question_number"]:
        raise HTTPException(
            status_code=400,
            detail="This is not the active question."
        )

    question_key = str(question_number)

    if question_key in game["closed_questions"]:
        raise HTTPException(
            status_code=410,
            detail="This question has already ended."
        )

    if (
        question_key in player["answers"]
        or question_key in player["pending_answers"]
    ):
        raise HTTPException(
            status_code=400,
            detail="You have already submitted an answer."
        )

    started_at = game["question_start_times"][question_key]
    elapsed = time.monotonic() - started_at

    if elapsed >= QUESTION_DURATION:

        close_question(room_code, question_number)

        raise HTTPException(
            status_code=408,
            detail="Time is up. Your answer was not recorded."
        )

    # Store the answer without awarding points yet.
    player["pending_answers"][question_key] = {
        "selected_option": answer.selected_option,
        "response_time_seconds": round(elapsed, 2)
    }

    return {
        "message": "Answer submitted successfully!",
        "question_number": question_number,
        "status": "pending",
        "message_to_player": "Your answer has been recorded. Scores will be revealed when the timer ends."
    }


# ==================================================
# LEADERBOARD
# ==================================================

def finish_game_if_due(room_code: str, game: dict) -> None:

    # Without this, the game only ended when the host pressed the button, and
    # everyone else was left staring at the last question until they refreshed.
    # Every endpoint that players or the host poll calls this first, so the
    # game finishes on schedule no matter whose page asks.
    if game["status"] != "playing":
        return

    last_question = len(game["questions"])

    if game["active_question_number"] != last_question:
        return

    question_key = str(last_question)

    started_at = game["question_start_times"].get(question_key)

    if started_at is None:
        return

    if time.monotonic() - started_at < QUESTION_DURATION + FINAL_REVEAL_SECONDS:
        return

    # Make sure the last question has been scored before the game is marked
    # finished, so the final leaderboard includes its points.
    if question_key not in game["closed_questions"]:
        close_question(room_code, last_question)

    game["status"] = "finished"


@app.get("/api/games/{room_code}/state")
async def get_game_state(room_code: str, player_id: str):

    # A refreshed page has lost every variable, but the browser kept the room
    # code and the player id. This endpoint turns those two values back into
    # "where is this player in the game", so the page can carry on instead of
    # sending the person back to the home screen.
    game = get_game_or_404(room_code)

    finish_game_if_due(room_code, game)

    player = players.get(player_id)

    if player is None or player["room_code"] != room_code:
        raise HTTPException(
            status_code=404,
            detail="That player is not part of this game."
        )

    active_question = game["active_question_number"]

    # Only this player's OWN earlier choice is returned (never the correct
    # answer), so a refreshed page can show the answer as already locked in
    # instead of letting the player try to answer twice.
    selected_option = None

    if active_question is not None:

        question_key = str(active_question)

        record = (
            player["pending_answers"].get(question_key)
            or player["answers"].get(question_key)
        )

        if record is not None:
            selected_option = record["selected_option"]

    return {
        "status": game["status"],
        "room_code": room_code,
        "topic": game["topic"],
        "total_questions": len(game["questions"]) or game["question_count"],
        "active_question_number": active_question,
        "player_name": player["player_name"],
        "selected_option": selected_option
    }


@app.get("/api/games/{room_code}/questions/{question_number}/result")
async def get_question_result(
    room_code: str,
    question_number: int,
    player_id: str
):

    # Reveals the correct answer and the explanation for ONE question, but only
    # once that question has ended. While it is open, the correct answer must
    # never leave the server, or anyone could read it from the network tab and
    # win. So every path below either refuses (404 or 409) or answers after
    # the question is closed.
    game = get_game_or_404(room_code)

    player = players.get(player_id)

    if player is None or player["room_code"] != room_code:
        raise HTTPException(
            status_code=404,
            detail="That player is not part of this game."
        )

    if question_number < 1 or question_number > len(game["questions"]):
        raise HTTPException(
            status_code=404,
            detail="That question does not exist."
        )

    question_key = str(question_number)

    started_at = game["question_start_times"].get(question_key)

    if started_at is None:
        raise HTTPException(
            status_code=409,
            detail="That question has not started yet."
        )

    if question_key not in game["closed_questions"]:

        # Questions are closed lazily, when somebody asks about them. If the
        # time is up but nobody has triggered the close yet, do it now so the
        # answer is available at the moment the timer reaches zero.
        if time.monotonic() - started_at >= QUESTION_DURATION:
            close_question(room_code, question_number)
        else:
            raise HTTPException(
                status_code=409,
                detail="That question is still open."
            )

    question = game["questions"][question_number - 1]

    # This player's own result for the question. A player who never answered
    # has no record, or a record with no selected option (timed out).
    record = player["answers"].get(question_key) or {}

    return {
        "question_number": question_number,
        "question": question["question"],
        "options": question["options"],
        "correct_answer": question["correct_answer"],
        "explanation": question.get("explanation", ""),
        "selected_option": record.get("selected_option"),
        "is_correct": bool(record.get("is_correct", False)),
        "points_awarded": record.get("points_awarded", 0),
        "streak_bonus": record.get("streak_bonus", 0)
    }


@app.get("/api/games/{room_code}/leaderboard")
async def get_leaderboard(room_code: str):

    game = get_game_or_404(room_code)

    return {
        "room_code": room_code,
        "leaderboard": game["leaderboard_snapshot"]
    }


# ==================================================
# GET GAME INFORMATION
# ==================================================

@app.get("/api/games/{room_code}")
async def get_game(room_code: str):

    game = get_game_or_404(room_code)

    return {
        "room_code": room_code,
        "title": game["title"],
        "topic": game["topic"],
        "difficulty": game["difficulty"],
        "question_count": game["question_count"],
        "status": game["status"],
        "current_question": game["active_question_number"],
        "total_questions": len(game["questions"])
    }


# ==================================================
# HEALTH CHECK
# ==================================================

@app.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "application": "PlayGo"
    }


@app.get("/api")
async def api_home():

    return {
        "message": "Welcome to the PlayGo API!",
        "status": "running"
    }
