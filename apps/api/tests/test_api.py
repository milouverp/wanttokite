from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_list_spots_returns_coordinates(client: TestClient, sample_data: object) -> None:
    spots = client.get("/spots").json()
    tarifa = next(s for s in spots if s["slug"] == "ES-TARIFA")
    assert tarifa["lat"] == 36.03
    assert tarifa["lon"] == -5.62


def test_filter_spots_by_month_and_level(client: TestClient, sample_data: object) -> None:
    march = {s["slug"] for s in client.get("/spots", params={"month": 3}).json()}
    assert march == {"MA-DAKHLA"}

    # Een spot met niveau "all" telt ook mee voor beginners.
    beginners = {s["slug"] for s in client.get("/spots", params={"level": "beginner"}).json()}
    assert beginners == {"ES-TARIFA", "MA-DAKHLA", "TZ-ZANZIBAR"}

    advanced = {s["slug"] for s in client.get("/spots", params={"level": "advanced"}).json()}
    assert advanced == {"ES-TARIFA"}


def test_spot_detail_and_404(client: TestClient, sample_data: object) -> None:
    detail = client.get("/spots/ES-TARIFA").json()
    assert detail["review_count"] == 0
    assert detail["avg_rating"] is None
    assert client.get("/spots/NOPE").status_code == 404


def test_operators_filter_by_country(client: TestClient, sample_data: object) -> None:
    names = [o["name"] for o in client.get("/operators", params={"country": "nl"}).json()]
    assert names == ["KiteActive"]


def test_trips_filter_by_price_and_operator_country(
    client: TestClient, sample_data: object
) -> None:
    cheap = client.get("/trips", params={"max_price": 1000}).json()
    assert [t["title"] for t in cheap] == ["Tarifa Spring Break"]
    assert cheap[0]["operator"]["country_of_origin"] == "NL"

    british = client.get("/trips", params={"operator_country": "GB"}).json()
    assert [t["spot_slug"] for t in british] == ["MA-DAKHLA"]


def test_create_and_list_reviews(client: TestClient, sample_data: object) -> None:
    payload = {
        "spot_slug": "ES-TARIFA",
        "author_name": "Milou",
        "rating": 4,
        "month_visited": 7,
        "body": "Harde Levante, maar wat een plek!",
    }
    created = client.post("/reviews", json=payload)
    assert created.status_code == 201

    reviews = client.get("/spots/ES-TARIFA/reviews").json()
    assert [r["rating"] for r in reviews] == [4]
    assert client.get("/spots/ES-TARIFA").json()["avg_rating"] == 4.0


def test_review_validation(client: TestClient, sample_data: object) -> None:
    bad = {"spot_slug": "ES-TARIFA", "author_name": "x", "rating": 9, "body": "te kort"}
    assert client.post("/reviews", json=bad).status_code == 422


def test_search_combines_month_budget_and_trips(client: TestClient, sample_data: object) -> None:
    results = client.get("/search", params={"month": 5, "max_price": 1000}).json()
    assert [r["spot"]["slug"] for r in results] == ["ES-TARIFA"]
    assert results[0]["trip_count"] == 1
    assert results[0]["cheapest_trip_price"] == "699.00"

    # Zonder budget komen ook spots zonder reizen mee, gesorteerd op aanbod.
    all_may = [r["spot"]["slug"] for r in client.get("/search", params={"month": 5}).json()]
    assert set(all_may[:2]) == {"ES-TARIFA", "MA-DAKHLA"}
    assert "TZ-ZANZIBAR" not in all_may
