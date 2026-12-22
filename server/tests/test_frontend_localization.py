from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]


def test_locale_provider_and_language_switch_cover_every_user_facing_surface():
    providers_source = (REPO_ROOT / "frontend/src/app/providers.tsx").read_text(encoding="utf-8")
    resources = (REPO_ROOT / "frontend/src/localization/resources.ts").read_text(encoding="utf-8")
    assert "<LocaleProvider>" in providers_source
    assert 'export type Locale = "tr" | "en"' in resources
    assert "const en: Record<keyof typeof tr, string>" in resources

    # Pages outside the signed-in shell own their language switch.
    standalone = [
        "frontend/src/screens/LandingPage.tsx",
        "frontend/src/screens/LoginPage.tsx",
        "frontend/src/screens/CourseReviewPolicyPage.tsx",
    ]
    for relative_path in standalone:
        source = (REPO_ROOT / relative_path).read_text(encoding="utf-8")
        assert "LanguageToggle" in source, relative_path
        assert "useLocale" in source, relative_path

    # Signed-in pages get it from the one shared shell instead of each drawing a header.
    shell = (REPO_ROOT / "frontend/src/components/layout/AppShell.tsx").read_text(encoding="utf-8")
    assert "<LanguageToggle" in shell and "useLocale" in shell
    shell_pages = [
        "frontend/src/screens/ChatPage.tsx",
        "frontend/src/screens/ProfilePage.tsx",
        "frontend/src/screens/CoursesPage.tsx",
        "frontend/src/screens/SchedulePage.tsx",
        "frontend/src/screens/DevPage.tsx",
        "frontend/src/screens/ScrumPage.tsx",
    ]
    for relative_path in shell_pages:
        source = (REPO_ROOT / relative_path).read_text(encoding="utf-8")
        assert "<AppShell" in source, relative_path
        assert "useLocale" in source, relative_path


def test_course_review_form_is_feature_gated_accessible_and_fully_localized():
    page = (REPO_ROOT / "frontend/src/screens/CourseReviewPolicyPage.tsx").read_text(encoding="utf-8")
    resources = (REPO_ROOT / "frontend/src/localization/resources.ts").read_text(encoding="utf-8")
    api = (REPO_ROOT / "frontend/src/lib/api.ts").read_text(encoding="utf-8")

    assert "policy?.enabled" in page
    assert "COURSE_REVIEW_DIMENSIONS.map" in page
    assert '<fieldset key={dimension}' in page
    assert 'type="radio"' in page and 'type="checkbox"' in page
    assert 'aria-label={t("review.scoreLabel"' in page
    assert "review.courseOnly" in page
    assert "aggregate.available" in page and "review.aggregateSuppressed" in page
    assert "deleteMyCourseReview" in page
    assert 'consent_version: "course-review-v1"' in page
    assert "submitCourseReview" in api and "fetchCourseReviewAggregate" in api

    for key in (
        "review.title",
        "review.difficulty",
        "review.workload",
        "review.learningValue",
        "review.organization",
        "review.satisfaction",
        "review.consent",
        "review.courseOnly",
        "review.aggregateSuppressed",
        "review.delete",
    ):
        assert resources.count(f'"{key}"') >= 2, key
