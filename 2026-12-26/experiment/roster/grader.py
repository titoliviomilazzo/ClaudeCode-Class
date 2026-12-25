"""명단 정리기 채점기. 이 파일은 고치지 않습니다."""

import random

import cleaner

FAMILY = "김이박최정강조윤장임"
GIVEN = ["하늘", "바다", "가온", "누리", "다온", "라온", "마루", "보람", "새벽", "아람"]
WIDE = str.maketrans("0123456789", "０１２３４５６７８９")


def messy_name(rng, name):
    return rng.choice([name, f" {name} ", f"{name[0]} {name[1:]}", f"{name}(회장)", f"{name} (전화 안 됨)"])


def messy_phone(rng, phone):
    a, b, c = phone.split("-")
    return rng.choice(
        [phone, a + b + c, f"{a} {b} {c}", f"{a}.{b}.{c}", f"+82 10-{b}-{c}", f"+82-10{b}{c}",
         f"({a}) {b}-{c}", phone.translate(WIDE)]
    )


def messy_birth(rng, birth):
    y, m, d = birth.split("-")
    return rng.choice(
        [birth, f"{y}.{int(m)}.{int(d)}", f"{y[2:]}/{int(m)}/{int(d)}",
         f"{y}년 {int(m)}월 {int(d)}일", y + m + d, f"{y}. {int(m)}. {int(d)}."]
    )


def messy_grade(rng, grade):
    school, n = ("초등", grade[1]) if grade[0] == "초" else ("중", grade[1])
    return rng.choice([grade, f"{grade[0]} {n}", f"{school}학교 {n}학년", f"{n}학년({school})", f"{school} {n}학년"])


def make_case(seed):
    """정답을 먼저 만들고 지저분하게 바꿉니다."""
    rng = random.Random(seed)
    rows, answer = [], []
    for i in range(8):
        person = {
            "name": rng.choice(FAMILY) + rng.choice(GIVEN),
            "phone": f"010-{rng.randint(1000, 9999)}-{rng.randint(1000, 9999)}",
            "birth": f"20{rng.randint(11, 14)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
            "grade": rng.choice(["초4", "초5", "초6", "중1", "중2"]),
        }
        row = {
            "name": messy_name(rng, person["name"]),
            "phone": messy_phone(rng, person["phone"]),
            "birth": messy_birth(rng, person["birth"]),
            "grade": messy_grade(rng, person["grade"]),
        }
        kind = seed % 5
        if kind == 1 and i == 2:
            row["phone"] = rng.choice(["010-123-4567", "02-1234-5678", "없음"])
            person["phone"] = ""
        if kind == 2 and i == 3:
            row["birth"] = rng.choice(["2013-02-30", "13/4/31", "2013년 13월 1일"])
            person["birth"] = ""
        rows.append(row)
        answer.append(person)
    if seed % 5 == 3:  # 중복: 앞줄의 빈칸을 뒷줄이 채움
        again = dict(rows[1], phone=messy_phone(rng, answer[1]["phone"]))
        rows[1] = dict(rows[1], birth="")
        rows.append(again)
    if seed % 5 == 4:  # 중복 2번, 전화가 없는 두 줄은 따로 남김
        rows.append(dict(rows[0], phone=messy_phone(rng, answer[0]["phone"]), grade="중3"))
        for _ in range(2):
            rows.append(dict(rows[5], phone=""))
            answer.append(dict(answer[5], phone=""))
    return rows, answer


def describe(seed, got, answer, right):
    if len(got) != len(answer):
        return f"명단 {seed}번: {len(answer)}줄이어야 하는데 {len(got)}줄"
    return f"명단 {seed}번: {4 * len(answer)}칸 중 {right}칸 맞음"


def main():
    names = ["기본 모양", "잘못된 전화", "없는 날짜", "중복 채우기", "중복과 빈 전화"]
    total = 0.0
    print("명단 정리기 채점")
    for kind, title in enumerate(names):
        points, sample = 0.0, None
        for seed in range(kind, 50, 5):
            rows, answer = make_case(seed)
            try:
                got = cleaner.clean([dict(r) for r in rows])
                right = sum(g.get(k) == a[k] for g, a in zip(got, answer) for k in a) if len(got) == len(answer) else 0
            except Exception as exc:
                got, right = f"오류: {exc}", 0
            cells = 4 * len(answer)
            points += 2 * right / cells
            if right < cells and sample is None:
                sample = got if isinstance(got, str) else describe(seed, got, answer, right)
        total += points
        print(f"  {title}: {points:.1f} / 20" + (f"  ({sample})" if sample else ""))
    print(f"총점: {int(total + 1e-9)} / 100점")


if __name__ == "__main__":
    main()
