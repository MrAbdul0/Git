from datetime import datetime, date

def parse_date(text):
    try:
        parsed = datetime.strptime(text.strip(), '%Y-%m-%d').date()
    except ValueError:
        raise ValueError('Date must be in YYYY-MM-DD format')
    if parsed > date.today():
        raise ValueError('Date cannot be in the future')
    return parsed

class Lead:
    def __init__(self, prospect, product, last_contacted):
        self.prospect = prospect
        self.product = product
        self.last_contacted = last_contacted

    def days_since_contact(self):
        return (date.today() - self.last_contacted).days

    def next_action(self):
        if self.days_since_contact() <= 2:
            return 'Wait!'
        elif self.days_since_contact() <= 5:
            return 'Send a reminder'
        else:
            return 'Call now!'

    def __str__(self):
        return f'{self.prospect} is interested in buying {self.product}. Last contacted is {self.days_since_contact()} days ago, {self.next_action()}'

class LeadTracker:
    def __init__(self):
        self.leads = []

    def add_lead(self,prospect, product, last_contacted):
        prospect = prospect.strip().lower()
        product = product.strip().lower()

        for lead in self.leads:
            if prospect == lead.prospect and product == lead.product:
                raise ValueError('Lead with this prospect and product already exists')

        if not prospect or not product:
            raise ValueError('Prospect or product cannot be empty')
        

        if not isinstance(last_contacted, date):
            raise ValueError('Last contacted must be a date')

        self.leads.append(Lead(prospect, product, last_contacted))
        return f'Lead for {prospect} interested in {product} added successfully'

    def find_lead(self, prospect):
        prospect = prospect.strip().lower()

        if not prospect:
            raise ValueError('Prospect name cannot be empty')
        
        for lead in self.leads:
            if prospect not in lead.prospect:
                continue
            return lead
        raise ValueError('Prospect not found')

    

    def run_menu(self):
        while True:
            choice = input('1. View lead  2. Add lead  3. Quit:')
            if choice == '1':

                try:
                    prospect = input('Enter the prospect name you want to view:')
                    lead = self.find_lead(prospect)
                    print(lead)
                except ValueError as e:
                    print(e)

            elif choice == '2':
                try:
                    prospect = input('Enter the prospect name you want to add to the lead:')
                    product = input('Enter the product name:')
                    last_contacted = parse_date(input('Enter the date last contacted (YYYY-MM-DD): '))
                    print(self.add_lead(prospect, product, last_contacted))
                except ValueError as e:
                    print(e)
                                   
            elif choice == '3':
                break
            else:
                print('Invalid choice enter 1, 2, or 3')



tracker = LeadTracker()
tracker.add_lead('David', 'Shoes', parse_date('2026-11-14'))
tracker.add_lead('Sarah', 'Shirts', parse_date('2026-11-15'))
tracker.add_lead('Aisha', 'Bags', parse_date('2026-11-12'))
tracker.add_lead('Michael', 'Watches', parse_date('2026-11-11'))
tracker.run_menu()

            