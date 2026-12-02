from datetime import datetime, date

def parsed_date(text):
    try:
        parsed = datetime.strptime(text.strip(), '%Y-%m-%d').date()
    except ValueError:
        raise ValueError('date must be in the format YYY-MM-DD')
    if parsed > date.today():
        raise ValueError('Date cannot be in the future')
    return parsed

class Lead:
    def __init__(self, prospect, product, last_contacted):
        self.prospect = prospect
        self.product = product
        self.last_contacted =last_contacted

    def days_last_contacted(self):
        return (date.today() - self.last_contacted).days
       

    def take_action(self):
        if self.days_last_contacted() <= 2:
            return "Wait!"
        elif self.days_last_contacted() >= 3 and  self.days_last_contacted() <= 5:
            return 'Send a message'
        else:
            return 'Call now!'

    def __str__(self):
        return f'{self.prospect} is interested in {self.product}, was contacted last {self.days_last_contacted()} days ago, {self.take_action()}'

    def __repr__(self):
        return self.__str__()


class Leadtracker:
    def __init__(self):
        self.leads = []

    def add_lead(self, prospect, product, last_contacted):
        prospect = prospect.strip().lower()
        product = product.strip().lower()

        if not prospect:
            raise ValueError('prospect name cannot be empty')
        if not product:
            raise ValueError('product name cannot be empty')

        if not isinstance (last_contacted, date):
            raise ValueError('date must be in the format YYY-MM-DD')

        for lead in self.leads:
            if prospect == lead.prospect and product == lead.product:
                raise ValueError('lead already exist')
        self.leads.append(Lead(prospect, product, last_contacted))
        return 'Lead added successfully'

    def view_all_leads(self):
        total_leads = []
        if not self.leads:
            raise ValueError('Lead catalogue is empty')
        for lead in self.leads:
            total_leads.append(lead)
        return total_leads
        

tracker = Leadtracker()
print(tracker.add_lead('Abdulhaqq', 'laptop', parsed_date('2026-11-23')))
print(tracker.view_all_leads())
        
        




    


   




