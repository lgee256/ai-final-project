from collections import Counter

import config
import main
import pytest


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


def test_read_csv_reads_rows_and_surfaces_missing_file(tmp_path):
    csv_path = tmp_path / "study.csv"
    csv_path.write_text(
        "날짜,과목,시간\n2026-01-01,영어,25\n",
        encoding="utf-8",
    )

    assert main.읽기(str(csv_path)) == [
        {"날짜": "2026-01-01", "과목": "영어", "시간": "25"}
    ]

    with pytest.raises(FileNotFoundError):
        main.읽기(str(tmp_path / "missing.csv"))


def test_refine_filters_invalid_hours_and_keeps_inclusive_boundaries():
    rows = [
        {"날짜": "2026-01-01", "과목": "영어", "시간": "0"},
        {"날짜": "2026-01-02", "과목": "영어", "시간": "600"},
        {"날짜": "2026-01-03", "과목": "영어", "시간": ""},
        {"날짜": "2026-01-04", "과목": "영어", "시간": "abc"},
        {"날짜": "2026-01-05", "과목": "영어", "시간": "-1"},
        {"날짜": "2026-01-06", "과목": "영어", "시간": "601"},
    ]

    kept, dropped = main.정제(rows, config.DOMAINS["공부시간"])

    assert kept == [
        ("2026-01-01", "영어", 0),
        ("2026-01-02", "영어", 600),
    ]
    assert dropped == {
        "수치가 비어 있음": 1,
        "숫자가 아님": 1,
        "범위 밖": 2,
    }


def test_study_csv_has_expected_cleaned_rows_and_subject_groups():
    settings = config.DOMAINS["공부시간"]
    rows = main.읽기(settings["파일"])

    kept, dropped = main.정제(rows, settings)

    assert len(rows) == 102
    assert len(kept) == 98
    assert dropped == {
        "수치가 비어 있음": 4,
        "숫자가 아님": 0,
        "범위 밖": 0,
    }
    assert Counter(분류 for _, 분류, _ in kept) == {
        "영어": 30,
        "수학": 31,
        "물리": 15,
        "프로그래밍": 22,
    }