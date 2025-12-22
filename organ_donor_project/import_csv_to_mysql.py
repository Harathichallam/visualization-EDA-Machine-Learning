# import csv
# import mysql.connector

# # Connect to MySQL
# conn = mysql.connector.connect(
#     host="localhost",
#     user="root",
#     password="",
#     database="organ_donation"
# )
# cursor = conn.cursor()

# # Open CSV file containing the donor and recipient data
# with open('donors_enhanced.csv', newline='') as csvfile:
#     donor_data = csv.DictReader(csvfile)

#     # Loop through each row in the CSV file for donor data
#     for row in donor_data:
#         donor_id = row['ID']
        
#         # Check if the donor ID already exists in the database
#         cursor.execute("SELECT COUNT(*) FROM donor_data WHERE ID = %s", (donor_id,))
#         exists = cursor.fetchone()[0]
        
#         # If the ID does not exist, insert the new donor record
#         if exists == 0:
#             try:
#                 cursor.execute("""
#                     INSERT INTO donor_data (
#                         ID, Name, Age, Gender, Blood_Group, HLA_Type, Organ_Type, Location,
#                         Contact, Address, Email, City, State, Latitude, Longitude, Full_Address, Hospital
#                     )
#                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
#                 """, (
#                     row['ID'], row['Name'], row['Age'], row['Gender'], row['Blood Group'], row['HLA Type'], row['Organ Type'],
#                     row['Location'], row['Contact'], row['Address'], row['Email'], row['City'], row['State'],
#                     row['Latitude'], row['Longitude'], row['Full Address'], row.get('Hospital', None)
#                 ))
#                 print(f"Inserted Donor ID: {donor_id} - Hospital: {row.get('Hospital', 'N/A')}")
#             except mysql.connector.Error as err:
#                 print(f"Error inserting donor record for ID {donor_id}: {err}")
#         else:
#             # If the donor ID exists, skip the insertion
#             print(f"Skipping duplicate donor entry with ID: {donor_id}")

# # Open CSV file containing the recipient data (assumed to be in a similar format to donor data)
# with open('recipients_enhanced.csv', newline='') as csvfile:
#     recipient_data = csv.DictReader(csvfile)

#     # Loop through each row in the CSV file for recipient data
#     for row in recipient_data:
#         recipient_id = row['ID']
        
#         # Check if the recipient ID already exists in the database
#         cursor.execute("SELECT COUNT(*) FROM recipient_data WHERE ID = %s", (recipient_id,))
#         exists = cursor.fetchone()[0]
        
#         # If the ID does not exist, insert the new recipient record
#         if exists == 0:
#             try:
#                 cursor.execute("""
#                     INSERT INTO recipient_data (
#                         ID, Name, Age, Gender, Blood_Group, Organ_Type, Location,
#                         Contact, Address, Email, City, State, Latitude, Longitude, Full_Address, Hospital
#                     )
#                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
#                 """, (
#                     row['ID'], row['Name'], row['Age'], row['Gender'], row['Blood Group'], row['Organ Type'],
#                     row['Location'], row['Contact'], row['Address'], row['Email'], row['City'], row['State'],
#                     row['Latitude'], row['Longitude'], row['Full Address'], row.get('Hospital', None)
#                 ))
#                 print(f"Inserted Recipient ID: {recipient_id} - Hospital: {row.get('Hospital', 'N/A')}")
#             except mysql.connector.Error as err:
#                 print(f"Error inserting recipient record for ID {recipient_id}: {err}")
#         else:
#             # If the recipient ID exists, skip the insertion
#             print(f"Skipping duplicate recipient entry with ID: {recipient_id}")

# # Commit the transaction
# conn.commit()

# # Close the database connection
# cursor.close()
# conn.close()

# print("CSV data successfully imported (with duplicate check for donor and recipient).")





import csv
import mysql.connector

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="organ_donation"
)
cursor = conn.cursor()

# Open the CSV file containing the hospital data for donors
with open('donors_enhanced.csv', newline='') as donor_file:
    donor_data = csv.DictReader(donor_file)

    # Loop through each row in the donor data CSV
    for row in donor_data:
        donor_id = row['ID']
        hospital = row.get('Hospital', None)  # Get Hospital data
        
        # Update the Hospital field for the donor data based on ID
        if hospital:  # Update only if Hospital is provided
            cursor.execute("""
                UPDATE donor_data
                SET Hospital = %s
                WHERE ID = %s
            """, (hospital, donor_id))
            print(f"Updated Donor ID: {donor_id} - Hospital: {hospital}")
        else:
            print(f"No hospital data for Donor ID: {donor_id}")

# Open the CSV file containing the hospital data for recipients
with open('recipients_enhanced.csv', newline='') as recipient_file:
    recipient_data = csv.DictReader(recipient_file)

    # Loop through each row in the recipient data CSV
    for row in recipient_data:
        recipient_id = row['ID']
        hospital = row.get('Hospital', None)  # Get Hospital data
        
        # Update the Hospital field for the recipient data based on ID
        if hospital:  # Update only if Hospital is provided
            cursor.execute("""
                UPDATE recipient_data
                SET Hospital = %s
                WHERE ID = %s
            """, (hospital, recipient_id))
            print(f"Updated Recipient ID: {recipient_id} - Hospital: {hospital}")
        else:
            print(f"No hospital data for Recipient ID: {recipient_id}")

# Commit the changes
conn.commit()

# Close the database connection
cursor.close()
conn.close()

print("Hospital data successfully updated.")
