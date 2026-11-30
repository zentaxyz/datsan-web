tools = [
    {
        "type": "function",
        "function": {
            "name": "get_customers",
            "description": "Get all customers from the database.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_customer",
            "description": "Search for customers by their name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "The customer name to search for.",
                    }
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_bookings",
            "description": "Get all sports field bookings.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge",
            "description": "Search local knowledge documents (PDF and TXT files).Use for questions about instructions, policies, FAQs,regulations, technical documentation and other stored documents.Returns relevant text with source filename and page number when available.",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "The question to search in the knowledge base.",
                    }
                },
                "required": ["question"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_fields",
            "description": "Get the list of all sport fields (sân) with their name, type and hourly price. Use this when the user asks to see or list the fields. Does NOT return booking tickets.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_field_by_id",
            "description": "Get info about one sport field by its id, e.g. SB01.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ma_san": {"type": "string", "description": "Field id, e.g. SB01"}
                },
                "required": ["ma_san"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_fields_by_type",
            "description": "Get sport fields of one type. Types: 1 = football, 2 = badminton, 3 = pickleball, 4 = tennis, 5 = basketball.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ma_loai_san": {
                        "type": "integer",
                        "description": "Field type id (1-5)",
                    }
                },
                "required": ["ma_loai_san"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_fields_by_name",
            "description": "Search sport fields by (part of) their name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "Part of the field name",
                    }
                },
                "required": ["keyword"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_field_schedule",
            "description": "Get the bookings of one field on one day (to see which hours are taken).",
            "parameters": {
                "type": "object",
                "properties": {
                    "ma_san": {"type": "string", "description": "Field id, e.g. SB01"},
                    "ngay_su_dung": {
                        "type": "string",
                        "description": "Date, YYYY-MM-DD",
                    },
                },
                "required": ["ma_san", "ngay_su_dung"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "is_field_available",
            "description": "Check whether one field is free in a time slot.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ma_san": {"type": "string"},
                    "ngay_su_dung": {"type": "string", "description": "YYYY-MM-DD"},
                    "gio_bat_dau": {"type": "string", "description": "HH:MM:SS"},
                    "gio_ket_thuc": {"type": "string", "description": "HH:MM:SS"},
                },
                "required": ["ma_san", "ngay_su_dung", "gio_bat_dau", "gio_ket_thuc"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_available_fields",
            "description": "List the fields that are free in a time slot, optionally filtered by field type.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ngay_su_dung": {"type": "string", "description": "YYYY-MM-DD"},
                    "gio_bat_dau": {"type": "string", "description": "HH:MM:SS"},
                    "gio_ket_thuc": {"type": "string", "description": "HH:MM:SS"},
                    "ma_loai_san": {
                        "type": "integer",
                        "description": "Optional field type id (1-5)",
                    },
                },
                "required": ["ngay_su_dung", "gio_bat_dau", "gio_ket_thuc"],
            },
        },
    },
]
