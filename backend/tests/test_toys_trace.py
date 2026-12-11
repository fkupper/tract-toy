"""Tests for specs/03-toys-trace.md."""


def test_toys_are_the_finishers_own_sorted_by_code(fin_1, fin_2):
    assert fin_1.get("/toys").json() == [
        {
            "id": 2, "toy_code": "TOY-A", "name": "Car",
            "retail_price_cents": 1000, "units_per_year": 10, "affected": False,
        },
        {
            "id": 1, "toy_code": "TOY-B", "name": None,
            "retail_price_cents": None, "units_per_year": None, "affected": False,
        },
    ]  # fmt: skip
    assert [toy["id"] for toy in fin_2.get("/toys").json()] == [3]


def test_toy_detail_has_every_source_of_every_part(fin_1):
    response = fin_1.get("/toys/2")

    assert response.status_code == 200
    assert response.json() == {
        "id": 2, "toy_code": "TOY-A", "name": "Car",
        "retail_price_cents": 1000, "units_per_year": 10, "affected": False,
        "parts": [
            {
                "part_id": "PRT-1", "name": "Wheel", "quantity": 4,
                "sources": [
                    {
                        "supplier_id": "SUP-1", "supplier_name": "Supplier 1",
                        "supplier_toy_count": 1,
                        "factory_id": "FAC-1", "factory_name": "Plant 1",
                        "address_line": "1 Road", "city": "Hanoi",
                        "country": "Vietnam", "unit_cost_cents": 440, "flagged": False,
                    },
                    {
                        "supplier_id": "SUP-2", "supplier_name": "Supplier 2",
                        "supplier_toy_count": 2,
                        "factory_id": "FAC-2", "factory_name": "Plant 2",
                        "address_line": "2 Road", "city": "Pune",
                        "country": "India", "unit_cost_cents": 418, "flagged": False,
                    },
                ],
            },
            {
                "part_id": "PRT-2", "name": "Axle", "quantity": None,
                "sources": [
                    {
                        "supplier_id": "SUP-2", "supplier_name": "Supplier 2",
                        "supplier_toy_count": 2,
                        "factory_id": "FAC-3", "factory_name": "Plant 3",
                        "address_line": None, "city": None,
                        "country": "India", "unit_cost_cents": None, "flagged": False,
                    },
                ],
            },
        ],
    }  # fmt: skip


def test_another_finishers_toy_looks_like_one_that_does_not_exist(fin_1, fin_2):
    missing = fin_1.get("/toys/999")
    assert missing.status_code == 404

    for client, toy_id in ((fin_1, 3), (fin_2, 2)):
        response = client.get(f"/toys/{toy_id}")
        assert response.status_code == 404
        assert response.json() == missing.json()


def test_suppliers_count_only_the_finishers_own_toys(fin_1, fin_2):
    def counts(client):
        return [(s["id"], s["toy_count"]) for s in client.get("/suppliers").json()]

    # TOY-A uses two parts from SUP-2 and counts once. SUP-3 is listed though unused.
    assert counts(fin_1) == [("SUP-2", 2), ("SUP-1", 1), ("SUP-3", 0)]
    assert counts(fin_2) == [("SUP-1", 1), ("SUP-2", 1), ("SUP-3", 0)]
