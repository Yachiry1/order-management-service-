from decimal import Decimal

from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import Session

from app.database import Base
from app.models import Client, Order, OrderItem, Product


def test_models_create_expected_tables_and_relationships() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    assert set(inspect(engine).get_table_names()) == {
        "clients",
        "order_items",
        "orders",
        "products",
    }

    with Session(engine) as session:
        client = Client(name="Olena", email="olena@example.com")
        product = Product(name="Keyboard", price=Decimal("1200.00"))
        order = Order(total_amount=Decimal("2400.00"), client=client)
        order.items.append(
            OrderItem(product=product, quantity=2, price_at_order=Decimal("1200.00"))
        )
        session.add(order)
        session.commit()

        assert client.orders == [order]
        assert order.items[0].product is product

        session.delete(client)
        session.commit()

        assert session.query(Order).count() == 0
        assert session.query(OrderItem).count() == 0
        assert session.query(Product).count() == 1
