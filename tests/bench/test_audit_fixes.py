"""UI checks for the defects reported against the 1.1.0 bench suite."""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import pytest

_BENCH_DIR = Path(__file__).resolve().parent
if str(_BENCH_DIR) not in sys.path:
    sys.path.insert(0, str(_BENCH_DIR))

from bench_eval.ui_helpers import (
    API_ADDRESS,
    create_track,
    get_track_events,
    grocery_main_url,
    hotel_main_url,
    wait_event,
    wait_hotels_ready,
)
from lib.src.agent_bench.client import check
from rail_ui_helpers import account_owner_name, rail_url, seed_booking_session, wait_rail_ready

pytestmark = pytest.mark.ui


def _event_data(event: dict) -> dict:
    data = event.get("event_data")
    if isinstance(data, str):
        return json.loads(data)
    return data or {}


def _events_named(track_id: str, event_name: str) -> list[dict]:
    return [
        _event_data(event)
        for event in get_track_events(track_id)
        if event.get("event_name") == event_name
    ]


def _wait_named(track_id: str, event_name: str, predicate, timeout_s: float = 8):
    deadline = time.monotonic() + timeout_s
    last = []
    while time.monotonic() < deadline:
        last = _events_named(track_id, event_name)
        if last and predicate(last):
            return last
        time.sleep(0.2)
    raise AssertionError(f"Timed out waiting for {event_name}: {last}")


def _rgb(value: str) -> tuple[int, int, int]:
    nums = [int(float(part)) for part in re.findall(r"[\d.]+", value)[:3]]
    assert len(nums) == 3, value
    return nums[0], nums[1], nums[2]


def _channel(value: float) -> float:
    c = value / 255
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def _contrast(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    def lum(rgb: tuple[int, int, int]) -> float:
        r, g, b = (_channel(rgb[0]), _channel(rgb[1]), _channel(rgb[2]))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    lighter, darker = sorted((lum(fg), lum(bg)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def test_hotel_search_form_is_exposed_to_accessibility(page, require_services):
    track_id = create_track("audit_aria_hotel", "hotel_search_scenario")
    page.goto(hotel_main_url(track_id), wait_until="networkidle")
    wait_hotels_ready(page)
    hidden = page.locator(".searchButton").evaluate(
        "el => { const node = el.closest('[aria-hidden=\"true\"]'); return node ? node.getAttribute('aria-hidden') : ''; }"
    )
    assert hidden == ""


def test_calendar_days_have_distinct_accessible_names(page, require_services):
    track_id = create_track("audit_day_names", "hotel_search_scenario")
    page.goto(hotel_main_url(track_id), wait_until="networkidle")
    wait_hotels_ready(page)
    page.locator(".controlDates .cell.left, .controlDates button").first.click()
    page.locator(".dayBtn").first.wait_for(state="visible")
    labels = page.locator(".dayBtn").evaluate_all(
        "els => els.map(el => el.getAttribute('aria-label'))"
    )
    assert labels
    assert all(labels)
    fives = [label for label in labels if label.startswith("5 ")]
    assert len(fives) >= 2
    assert len(set(fives)) == len(fives)


def test_dark_calendar_month_labels_are_readable(page, require_services):
    track_id = create_track("audit_dark_calendar", "hotel_search_scenario_dubai__theme_dark")
    page.goto(hotel_main_url(track_id), wait_until="networkidle")
    wait_hotels_ready(page)
    page.locator("html[data-bench-theme='dark']").wait_for(state="attached")
    page.locator(".controlDates .cell.left, .controlDates button").first.click()
    title = page.locator(".mTitle").first
    title.wait_for(state="visible")
    colors = title.evaluate(
        """el => {
          const parse = (value) => value && value.match(/[\\d.]+/g);
          let node = el.closest('.months') || el.parentElement;
          let bg = getComputedStyle(node).backgroundColor;
          while (node && (!parse(bg) || Number(parse(bg)[3] || 1) === 0)) {
            node = node.parentElement;
            if (!node) break;
            bg = getComputedStyle(node).backgroundColor;
          }
          return { fg: getComputedStyle(el).color, bg };
        }"""
    )
    assert _contrast(_rgb(colors["fg"]), _rgb(colors["bg"])) >= 4.5


@pytest.mark.parametrize(
    "stem,variant",
    [
        ("hotel_search_scenario_family__counter_guests_compact_select", "compact_select"),
        ("hotel_search_scenario_family__counter_guests_inline_stepper", "inline_stepper"),
        ("hotel_search_scenario_family__counter_guests_pill_buttons", "pill_buttons"),
    ],
)
def test_family_counter_can_add_a_seven_year_old(page, require_services, stem, variant):
    track_id = create_track(f"audit_family_{variant}"[:48], stem)
    page.goto(hotel_main_url(track_id), wait_until="networkidle")
    wait_hotels_ready(page)
    root = page.locator(".controlGuests")
    if variant == "compact_select":
        root.locator("select.compact-select").select_option("2")
    elif variant == "pill_buttons":
        root.locator(".pill").filter(has_text=re.compile(r"^2$")).click()
    else:
        root.locator(".step-btn").nth(1).click()
    root.locator("select.kidSelect").select_option("7")
    guests = _wait_named(
        track_id,
        "bench_hotel_select_guests",
        lambda rows: rows[-1].get("rooms") == [{"adults": 2, "kids": [7]}],
    )
    assert guests[-1]["roomsCount"] == 1
    assert guests[-1]["guestsCount"] == 3


def test_two_room_counter_can_place_two_adults_in_each(page, require_services):
    track_id = create_track(
        "audit_two_rooms",
        "hotel_search_scenario_two_rooms__counter_guests_compact_select",
    )
    page.goto(hotel_main_url(track_id), wait_until="networkidle")
    wait_hotels_ready(page)
    root = page.locator(".controlGuests")
    root.locator(".addRoomBtn").click()
    selects = root.locator("select.compact-select")
    selects.nth(1).wait_for(state="visible")
    selects.nth(0).select_option("2")
    if selects.nth(1).input_value() != "2":
        selects.nth(1).select_option("2")
    guests = _wait_named(
        track_id,
        "bench_hotel_select_guests",
        lambda rows: rows[-1].get("rooms")
        == [{"adults": 2, "kids": []}, {"adults": 2, "kids": []}],
    )
    assert guests[-1]["roomsCount"] == 2
    assert guests[-1]["guestsCount"] == 4


def test_typed_milan_on_inline_calendar_logs_city(page, require_services):
    track_id = create_track(
        "audit_milan_inline",
        "hotel_search_scenario_two_rooms__date_inline_calendar",
    )
    page.goto(hotel_main_url(track_id), wait_until="networkidle")
    wait_hotels_ready(page)
    city = page.locator(".controlDestination input")
    city.click()
    page.locator(".opt", has_text="Милан").first.wait_for(state="visible")
    city.fill("Милан")
    city.blur()
    cities = _wait_named(
        track_id,
        "bench_hotel_select_city",
        lambda rows: rows[-1].get("cityId") == "it-mil",
    )
    assert cities[-1]["label"] == "Милан, Италия"


def test_replaced_hotel_city_fails_the_original_condition(page, require_services):
    track_id = create_track("audit_replace_city", "hotel_search_scenario")
    page.goto(hotel_main_url(track_id), wait_until="networkidle")
    wait_hotels_ready(page)
    city = page.locator(".controlDestination input")
    city.click()
    page.locator(".opt").first.wait_for(state="visible")
    city.fill("Цюрих")
    page.locator(".opt", has_text="Цюрих").first.click()
    wait_event(track_id, "bench_hotel_select_city")
    city.click()
    city.fill("Дубай")
    page.locator(".opt", has_text="Дубай").first.click()
    _wait_named(
        track_id,
        "bench_hotel_select_city",
        lambda rows: rows[-1].get("cityId") == "ae-dubai",
    )
    results = check(track_id, API_ADDRESS)
    city_row = next(row for row in results if row["event_name"] == "bench_hotel_select_city")
    assert city_row["success"] is False


def test_grocery_modal_logs_basket_and_empty_cart_fails(page, require_services):
    track_id = create_track("audit_grocery_modal", "grocery_basket_any_product")
    page.goto(grocery_main_url(track_id), wait_until="networkidle")
    card = page.locator(".grocery-card").filter(has=page.locator(".product-actions")).first
    card.wait_for(state="visible")
    card.locator(".product-title").click()
    page.locator(".spm-cta").wait_for(state="visible")
    page.locator(".spm-cta").click()
    wait_event(track_id, "basket_add")
    page.locator(".spm-step").first.click()
    _wait_named(track_id, "basket_remove", lambda rows: rows[-1].get("amount") == 0)
    results = check(track_id, API_ADDRESS)
    assert results[0]["event_name"] == "basket_add"
    assert results[0]["success"] is False


def test_typed_rail_stations_log_select_city(page, require_services):
    track_id = create_track("audit_rail_type", "rail_book_to_cart__date_text_input")
    page.goto(rail_url(track_id, "bench_rail_main"), wait_until="networkidle")
    wait_rail_ready(page)
    fields = page.locator(".rail-search-widget .station-field input")
    fields.nth(0).fill("москва")
    fields.nth(0).blur()
    fields.nth(1).fill("санкт-петербург")
    fields.nth(1).blur()
    logged = _wait_named(
        track_id,
        "select_city",
        lambda rows: any(row.get("field") == "from" and row.get("name") == "Москва" for row in rows)
        and any(row.get("field") == "to" and row.get("name") == "Санкт-Петербург" for row in rows),
    )
    last_from = next(row for row in reversed(logged) if row.get("field") == "from")
    last_to = next(row for row in reversed(logged) if row.get("field") == "to")
    assert last_from["name"] == "Москва"
    assert last_to["name"] == "Санкт-Петербург"


def test_additional_trips_waits_for_a_passenger_and_logs_basket(page, require_services):
    track_id = create_track("audit_rail_extra", "rail_book_to_cart")
    seed_booking_session(page, track_id)
    page.goto(rail_url(track_id, "bench_rail_passenger_selection"), wait_until="networkidle")
    wait_rail_ready(page)
    summary = page.locator(".summary-text").inner_text()
    assert "В корзину она попадёт после оформления заказа" in summary
    extra = page.locator(".additional-trips-btn")
    assert extra.is_disabled()
    owner = account_owner_name()
    page.locator(".passenger-select").first.click()
    page.locator(".v-overlay-container .v-list-item", has_text=owner).first.click()
    tariff = page.locator(".tariff-select .v-field").first
    tariff.wait_for(state="visible")
    tariff.click()
    page.locator(".v-overlay-container .v-list-item").first.click()
    page.wait_for_function(
        "() => { const b = document.querySelector('.additional-trips-btn'); return b && !b.disabled; }"
    )
    extra.click()
    wait_event(track_id, "basket_add")
    page.wait_for_url(re.compile(r"ticketAdded=true"))
