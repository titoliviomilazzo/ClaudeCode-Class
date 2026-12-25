"""스네이크 AI 채점기. 이 파일은 고치지 않습니다."""

import json
import random
import time
from pathlib import Path

import snake_ai

SIZE, GAMES, HUNGER, SECONDS = 12, 5, 288, 10
MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def play(seed):
    rng = random.Random(seed)
    snake = [(6, 5), (6, 4), (6, 3)]

    def new_apple():
        body = set(snake)
        return rng.choice([(r, c) for r in range(SIZE) for c in range(SIZE) if (r, c) not in body])

    apple = new_apple()
    frames, hungry, spent = [[list(snake), apple]], 0, 0.0
    while True:
        start = time.perf_counter()
        try:
            move = snake_ai.choose_move(list(snake), apple, SIZE)
            dr, dc = MOVES[move]
        except Exception as exc:
            return len(snake), f"오류: {type(exc).__name__} {exc}", frames
        spent += time.perf_counter() - start
        if spent > SECONDS:
            return len(snake), "계산 시간 초과", frames
        head = (snake[0][0] + dr, snake[0][1] + dc)
        eats = head == apple
        body = snake if eats else snake[:-1]  # 꼬리는 함께 움직이므로 꼬리 칸은 비켜 줍니다
        if not (0 <= head[0] < SIZE and 0 <= head[1] < SIZE):
            return len(snake), "벽에 부딪힘", frames
        if head in body:
            return len(snake), "몸에 부딪힘", frames
        snake = [head] + body
        hungry = 0 if eats else hungry + 1
        if len(snake) == SIZE * SIZE:
            frames.append([list(snake), head])
            return len(snake), "판을 가득 채움", frames
        if eats:
            apple = new_apple()
        frames.append([list(snake), apple])
        if hungry >= HUNGER:
            return len(snake), "사과를 오래 못 먹음", frames


PAGE = """<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>스네이크 다시 보기</title><style>body{font:18px system-ui,sans-serif;text-align:center;background:#f4f6f3;color:#1d2b22}
canvas{width:min(92vw,480px);background:#fff;border:2px solid #1d2b22}input{width:min(92vw,480px)}</style>
<h1>가장 잘한 판</h1><canvas id="c" width="480" height="480"></canvas><p id="t"></p>
<input id="s" type="range" min="0" value="0" aria-label="장면"><script>
const F=DATA,N=SIZE,g=c.getContext("2d"),k=480/N;s.max=F.length-1;let i=0,hold=false;
function draw(){const [b,a]=F[i];g.clearRect(0,0,480,480);g.fillStyle="#c8372d";g.fillRect(a[1]*k+8,a[0]*k+8,k-16,k-16);
b.forEach((p,j)=>{g.fillStyle=j?"#3f8f5b":"#17452a";g.fillRect(p[1]*k+1,p[0]*k+1,k-2,k-2)});
t.textContent="길이 "+b.length+" / "+N*N+"   움직임 "+i;s.value=i}
s.oninput=()=>{hold=true;i=+s.value;draw()};
setInterval(()=>{if(!hold&&i<F.length-1){i=Math.min(F.length-1,i+Math.max(1,Math.floor(F.length/900)));draw()}},50);draw()</script></html>"""


def main():
    print("스네이크 AI 채점")
    total, best = 0.0, (0, [])
    for game in range(GAMES):
        length, reason, frames = play(100 + game)
        points = 100 * length / (SIZE * SIZE)
        total += points
        if length > best[0]:
            best = (length, frames)
        print(f"  {game + 1}판: 길이 {length} / {SIZE * SIZE}  ({reason})")
    page = PAGE.replace("DATA", json.dumps(best[1], separators=(",", ":"))).replace("N=SIZE", f"N={SIZE}")
    Path(__file__).with_name("replay.html").write_text(page, encoding="utf-8")
    print(f"총점: {int(total / GAMES + 1e-9)} / 100점")


if __name__ == "__main__":
    main()
