from google_sheets import GoogleSheet

sheet = GoogleSheet('./credentials.json', '1hwc0grllapyAEztcmKU-lI2vxwI0MZpJeJUFgsw9c5s', 'Sheet1')
id = sheet.add_row(['1', '2', '3', '4'])
sheet.edit_cell(id)[2] = 'new 3'