from  slas.models import SLA

def create_update_sla(company,data):
    sla,created = SLA.objects.update_or_create(
        company=company,
        priority = data.get('priority'),
        defaults={
            'response_time': data.get('response_time'),
            'resolution_time': data.get('resolution_time'),
            'is_active': data.get('is_active', True)
        }
    )
    return sla

def get_sla_by_priority(company,priority):
    return SLA.objects.filter(company=company,priority=priority,
                              is_active=True).first()

def list_sla(company):
    return SLA.objects.filter(company=company)
