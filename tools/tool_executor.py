from functions.booking import Booking
from functions.customer import Customer
from functions.fields import Fields
from functions.knowledge import Knowledge

customer = Customer()
booking = Booking()
fields = Fields()
knowledge = Knowledge()


def execute_function(function_name, arguments=None):
    if arguments is None:
        arguments = {}

    # CUSTOMER
    if function_name == "get_customers":
        return customer.get_customers()

    elif function_name == "search_customer":
        return customer.search_customer(arguments["name"])

    # BOOKING

    elif function_name == "get_bookings":
        return booking.get_bookings()

    # FIELDS
    elif function_name == "get_fields":
        return fields.get_fields()

    elif function_name == "get_field_by_id":
        return fields.get_field_by_id(arguments["ma_san"])

    elif function_name == "get_fields_by_type":
        return fields.get_fields_by_type(arguments["ma_loai_san"])

    elif function_name == "search_fields_by_name":
        return fields.search_fields_by_name(arguments["keyword"])

    elif function_name == "get_field_schedule":
        return fields.get_field_schedule(arguments["ma_san"], arguments["ngay_su_dung"])

    elif function_name == "is_field_available":
        try:
            result = fields.is_field_available(
                arguments["ma_san"],
                arguments["ngay_su_dung"],
                arguments["gio_bat_dau"],
                arguments["gio_ket_thuc"],
            )

            return {"available": result}
        except ValueError as e:
            return {"error": str(e)}

    elif function_name == "get_available_fields":
        try:
            return fields.get_available_fields(
                arguments["ngay_su_dung"],
                arguments["gio_bat_dau"],
                arguments["gio_ket_thuc"],
                arguments.get("ma_loai_san"),
            )
        except ValueError as e:
            return {"error": str(e)}

    # RAG
    elif function_name == "search_knowledge":
        return knowledge.search_knowledge(arguments["question"])

    return {"error": f"Function '{function_name}' không tồn tại."}
