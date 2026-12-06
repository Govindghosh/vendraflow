from app.models.quotation import SupplierQuotation
from app.seeds.seed_all import seed_all_demo_data


async def test_full_synthetic_seeder_counts_and_idempotency(db_session):
    counts = await seed_all_demo_data(db_session)
    assert counts["organizations"] >= 3
    assert counts["users"] >= 20
    assert counts["suppliers"] >= 30
    assert counts["purchase_requests"] >= 50
    assert counts["quotations"] >= 30
    assert counts["knowledge_documents"] >= 10
    assert counts["purchase_orders"] >= 20

    poisoned = (
        db_session.query(SupplierQuotation)
        .filter(SupplierQuotation.prompt_injection_detected.is_(True))
        .all()
    )
    assert len(poisoned) >= 3

    # Running a second time is strictly idempotent
    second_counts = await seed_all_demo_data(db_session)
    assert second_counts == counts
