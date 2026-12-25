"""명단 정리기 (시작 코드). clean()을 고쳐 점수를 올리세요."""


def clean(rows):
    result = []
    for row in rows:
        result.append(
            {
                "name": row["name"].strip(),
                "phone": row["phone"].replace(" ", "-").replace(".", "-"),
                "birth": row["birth"].replace(".", "-").replace("/", "-"),
                "grade": row["grade"].replace(" ", ""),
            }
        )
    return result
