permissions_list = [
            "CREATE_TICKET",
            "UPDATE_TICKET",
            "ASSIGN_TICKET",
            "CHANGE_STATUS",
            "VIEW_OWN_TICKETS",
            "VIEW_ALL_TICKETS",
            "VIEW_ANALYTICS",
            "CONFIGURE_SLA",
            "MANAGE_USERS",
            "MANAGE_ROLES",
            "MANAGE_COMPANY",
        ]


roles_config = {

            "SuperAdmin": permissions_list, 

            "Admin": [
                "CREATE_TICKET",
                "UPDATE_TICKET",
                "ASSIGN_TICKET",
                "CHANGE_STATUS",
                "VIEW_ALL_TICKETS",
                "VIEW_ANALYTICS",
                "CONFIGURE_SLA",
                "MANAGE_USERS",
            ],

            "Manager": [
                "VIEW_ALL_TICKETS",
                "VIEW_ANALYTICS",
            ],

            "Agent": [
                "CREATE_TICKET",
                "UPDATE_TICKET",
                "CHANGE_STATUS",
                "VIEW_OWN_TICKETS",
            ],

            "User": [
                "VIEW_ALL_TICKETS",
                "VIEW_ANALYTICS",
            ],
            
        }