import pandas as pd
import random
from faker import Faker
import numpy as np

# Initialize faker with Indian locale at the top
fake = Faker('en_IN')

# Comprehensive Indian cities with states and approximate coordinates
INDIAN_CITIES = {
    'Mumbai': {'state': 'Maharashtra', 'lat': 19.0760, 'lon': 72.8777},
    'Delhi': {'state': 'Delhi', 'lat': 28.7041, 'lon': 77.1025},
    'Bangalore': {'state': 'Karnataka', 'lat': 12.9716, 'lon': 77.5946},
    'Hyderabad': {'state': 'Telangana', 'lat': 17.3850, 'lon': 78.4867},
    'Chennai': {'state': 'Tamil Nadu', 'lat': 13.0827, 'lon': 80.2707},
    'Kolkata': {'state': 'West Bengal', 'lat': 22.5726, 'lon': 88.3639},
    'Pune': {'state': 'Maharashtra', 'lat': 18.5204, 'lon': 73.8567},
    'Jaipur': {'state': 'Rajasthan', 'lat': 26.9124, 'lon': 75.7873},
    'Lucknow': {'state': 'Uttar Pradesh', 'lat': 26.8467, 'lon': 80.9462},
    'Ahmedabad': {'state': 'Gujarat', 'lat': 23.0225, 'lon': 72.5714},
    'Bhopal': {'state': 'Madhya Pradesh', 'lat': 23.2599, 'lon': 77.4126},
    'Patna': {'state': 'Bihar', 'lat': 25.5941, 'lon': 85.1376},
    'Visakhapatnam': {'state': 'Andhra Pradesh', 'lat': 17.6868, 'lon': 83.2185},
    'Indore': {'state': 'Madhya Pradesh', 'lat': 22.7196, 'lon': 75.8577},
    'Thane': {'state': 'Maharashtra', 'lat': 19.2183, 'lon': 72.9781},
    'Kanpur': {'state': 'Uttar Pradesh', 'lat': 26.4499, 'lon': 80.3319},
    'Nagpur': {'state': 'Maharashtra', 'lat': 21.1458, 'lon': 79.0882},
    'Gurgaon': {'state': 'Haryana', 'lat': 28.4595, 'lon': 77.0266},
    'Noida': {'state': 'Uttar Pradesh', 'lat': 28.5355, 'lon': 77.3910},
    'Agra': {'state': 'Uttar Pradesh', 'lat': 27.1767, 'lon': 78.0081},
    'Vadodara': {'state': 'Gujarat', 'lat': 22.3072, 'lon': 73.1812},
    'Surat': {'state': 'Gujarat', 'lat': 21.1702, 'lon': 72.8311},
    'Ludhiana': {'state': 'Punjab', 'lat': 30.9010, 'lon': 75.8573},
    'Coimbatore': {'state': 'Tamil Nadu', 'lat': 11.0168, 'lon': 76.9558},
    'Kochi': {'state': 'Kerala', 'lat': 9.9312, 'lon': 76.2673},
    # Add all your specific cities from the dataset
    'karauli': {'state': 'Rajasthan', 'lat': 26.4983, 'lon': 77.0275},
    'gwalior': {'state': 'Madhya Pradesh', 'lat': 26.2183, 'lon': 78.1828},
    'bharatpur': {'state': 'Rajasthan', 'lat': 27.2156, 'lon': 77.4928},
    'alwar': {'state': 'Rajasthan', 'lat': 27.5535, 'lon': 76.6346},
    'barmer': {'state': 'Rajasthan', 'lat': 25.7463, 'lon': 71.3924},
    'bikaner': {'state': 'Rajasthan', 'lat': 28.0229, 'lon': 73.3119},
    'sawai madhopur': {'state': 'Rajasthan', 'lat': 26.0239, 'lon': 76.3447},
    'bundi': {'state': 'Rajasthan', 'lat': 25.4419, 'lon': 75.6397},
    'jodhpur': {'state': 'Rajasthan', 'lat': 26.2389, 'lon': 73.0243},
    'udaipur': {'state': 'Rajasthan', 'lat': 24.5854, 'lon': 73.7125},
    'pali': {'state': 'Rajasthan', 'lat': 25.7728, 'lon': 73.3239},
    'dholpur': {'state': 'Rajasthan', 'lat': 26.7025, 'lon': 77.8934}
}


# Hospitals mapped to cities
HOSPITALS_BY_CITY = {
    'Delhi': ['AIIMS Delhi', 'Fortis Escorts', 'Max Hospital Saket'],
    'Mumbai': ['Lilavati Hospital', 'Kokilaben Ambani Hospital', 'Hinduja Hospital'],
    'Hyderabad': ['Apollo Health City', 'Care Hospitals'],
    'Bangalore': ['Manipal Hospital', 'Narayana Health'],
    'Chennai': ['Apollo Chennai', 'MIOT International'],
    'Pune': ['Jehangir Hospital', 'Sahyadri Hospital'],
    'Jaipur': ['Fortis Jaipur', 'SMS Hospital'],
    'Lucknow': ['SGPGIMS', 'Sahara Hospital'],
    'default': ['Medicare General Hospital', 'City Care Hospital', 'Global Health']
}

def assign_hospital(city):
    """Assign hospital based on city"""
    hospitals = HOSPITALS_BY_CITY.get(city.title(), HOSPITALS_BY_CITY['default'])
    return random.choice(hospitals)

def generate_email(name):
    """Generate realistic email from name"""
    try:
        name_parts = str(name).lower().split()
        domain = random.choice(['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com'])
        if len(name_parts) >= 2:
            return f"{name_parts[0][0]}{name_parts[-1]}{random.randint(10,99)}@{domain}"
        else:
            return f"{name_parts[0]}{random.randint(100,999)}@{domain}"
    except:
        return f"user{random.randint(1000,9999)}@{domain}"

def clean_phone_number(phone):
    """Convert phone numbers to proper 10-digit strings"""
    if pd.isna(phone):
        return generate_realistic_indian_number()
    phone = str(phone).strip().split('.')[0]  # Remove .0 if present
    if len(phone) == 10 and phone.isdigit():
        return phone
    return generate_realistic_indian_number()

def generate_realistic_indian_number():
    """Generate realistic 10-digit Indian mobile number"""
    prefixes = ['7', '8', '9']  # Indian mobile number prefixes
    return random.choice(prefixes) + ''.join([str(random.randint(0, 9)) for _ in range(9)])

def get_city_info(city_name):
    """Get state and coordinates for a city with fallback to nearby location"""
    city_lower = city_name.lower()
    for city, data in INDIAN_CITIES.items():
        if city.lower() == city_lower:
            return data
    
    # If city not found, find the closest match or use default
    for city in INDIAN_CITIES:
        if city_name.lower() in city.lower() or city.lower() in city_name.lower():
            return INDIAN_CITIES[city]
    
    # Default to Delhi if no match found
    return INDIAN_CITIES['Delhi']

def enhance_location(row):
    """Add detailed location information with coordinates"""
    city = str(row['Location']).title() if pd.notna(row['Location']) else random.choice(list(INDIAN_CITIES.keys()))
    
    city_info = get_city_info(city)
    
    # Handle address
    if pd.isna(row['Address']) or str(row['Address']).strip().lower() in ['unknown', 'nan']:
        address = f"{random.randint(1, 999)}, {fake.street_name()}"
    else:
        address = str(row['Address']).split(',')[0].strip()
    
    full_address = f"{address}, {city}, {city_info['state']}, India"
    hospital_name = assign_hospital(city)

    # ✅ Explicitly return hospital name with correct key
    return pd.Series({
        'Email': generate_email(row['Name']),
        'City': city,
        'State': city_info['state'],
        'Latitude': city_info['lat'],
        'Longitude': city_info['lon'],
        'Full Address': full_address,
        'Hospital': hospital_name  # ✅ Ensure this key is exactly "Hospital"
    })


def load_and_clean_data(filepath):
    """Load and clean the raw data"""
    df = pd.read_csv(filepath)
    df['Contact'] = df['Contact'].apply(clean_phone_number)
    df['Address'] = df['Address'].fillna('Unknown')
    df['Location'] = df['Location'].fillna('Unknown')
    return df

# Main execution
# Main execution
if __name__ == "__main__":
    try:
        # Process donors data
        donors = load_and_clean_data('donors_enhanced.csv')
        donors_extended_info = donors.apply(enhance_location, axis=1)
        donors_extended = pd.concat([donors, donors_extended_info], axis=1)
        donors_extended.to_csv('donors_enhanced.csv', index=False)
        
        # Process recipients data
        recipients = load_and_clean_data('recipients_enhanced.csv')
        recipients_extended_info = recipients.apply(enhance_location, axis=1)
        recipients_extended = pd.concat([recipients, recipients_extended_info], axis=1)
        recipients_extended.to_csv('recipients_enhanced.csv', index=False)
        
        print("Data enhancement completed successfully!")
        print(f"Enhanced donors saved to: donors_enhanced.csv ({len(donors_extended)} records)")
        print(f"Enhanced recipients saved to: recipients_enhanced.csv ({len(recipients_extended)} records)")
    
    except Exception as e:
        print(f"Error occurred: {str(e)}")
        print("Please ensure:")
        print("1. The input CSV files (donors_data.csv and recipients_data.csv) exist in the same directory")
        print("2. The files contain the required columns (Name, Location, Address, Contact)")
        print("3. You have installed the required packages (pandas, faker)")