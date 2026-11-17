from datetime import datetime, date

def parse_date(text):
    try:
        parsed = datetime.strptime(text.strip(), '%Y-%m-%d').date()
    except ValueError:
        raise ValueError('Date must be in the format (YYY-MM-DD)')
    if parsed > date.today():
        raise ValueError('Date cannot be in the future')
    return parsed

class Lead:
    def __init__(self, prospect, product, last_contacted):
        self.prospect = prospect
        self.product = product
        self.last_contacted = last_contacted

    def days_last_contacted(self):
        return (date.today() - self.last_contacted).days

    def action(self):
        if self.days_last_contacted() <= 2:
            return "Don't contact yet"
        elif self.days_last_contacted() >= 2 and self.days_last_contacted() <= 3:
            return 'First follow up with a message'
        elif self.days_last_contacted() >= 3 and self.days_last_contacted() <= 7: 
            return 'Second follow up with a message'
        else:
            return 'Call now!'

    def __str__(self):
        return f"A potential prospect '{self.prospect}' is interested in {self.product}, was last contacted {self.days_last_contacted()} days ago: {self.action()} recommended"

    def to_dict(self):
        return {"prospect": self.prospect, "product": self.product, "last_contacted": self.last_contacted.isoformat(), "days_last_contacted": self.days_last_contacted(), "action": self.action()}

class LeadTracker:
    def __init__(self):
        self.leads = []

    def add_lead(self, prospect, product, last_contacted):
        prospect = prospect.strip().lower()
        product = product.strip().lower()

        if not prospect:
            raise ValueError('Prospect name cannot be empty')
        if not product:
            raise ValueError('Product name cannot be empty')

        for item in self.leads:
            if prospect == item.prospect and product == item.product:
                raise ValueError('Lead already exist')

        if not isinstance(last_contacted, date):
            raise ValueError('Last contacted has to be a date')
        
        self.leads.append(Lead(prospect, product, last_contacted))
        return f"Lead with prospect name '{prospect}' and product '{product}' has been added successfully!"


    def view_all_leads(self):
        container = []
        for lead in self.leads:
            container.append(lead)
        return container
        


#tracker = LeadTracker()
dictate = Lead('Abdulhaqq', 'laptop', parse_date('2026-11-11'))
print(dictate.to_dict())

#leads = tracker.view_all_leads()
#if not leads:
#   print('No leads available')

#for lead in leads:
#    print(lead)

#print(f'Total leads: {len(leads)}')






