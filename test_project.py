import config
import main


def test_study_subject_aliases_are_normalized():
    rows = [
        {"날짜": "2026-01-01", "과목": "English", "시간": "10"},
        {"날짜": "2026-01-01", "과목": "영 어", "시간": "20"},
        {"날짜": "2026-01-01", "과목": "영어 ", "시간": "30"},
        {"날짜": "2026-01-01", "과목": "Math", "시간": "40"},
        {"날짜": "2026-01-01", "과목": "수 학", "시간": "50"},
        {"날짜": "2026-01-01", "과목": "수학 ", "시간": "60"},
        {"날짜": "2026-01-01", "과목": "물 리", "시간": "70"},
        {"날짜": "2026-01-01", "과목": "Programming", "시간": "80"},
        {"날짜": "2026-01-01", "과목": "프로그래밍 ", "시간": "90"},
    ]

    kept, dropped = main.정제(rows, config.DOMAINS["공부시간"])

    assert [분류 for _, 분류, _ in kept] == [
        "영어", "영어", "영어",
        "수학", "수학", "수학",
        "물리",
        "프로그래밍", "프로그래밍",
    ]
    assert sum(dropped.values()) == 0


def test_domains_without_aliases_keep_original_category_text():
    rows = [{"날짜": "2026-01-01", "항목": "식비 ", "금액": "10"}]

    kept, dropped = main.정제(rows, config.DOMAINS["가계부"])

    assert kept == [("2026-01-01", "식비 ", 10)]
    assert sum(dropped.values()) == 0