import sqlite3

connection = sqlite3.connect("output/tickets.db")
cursor = connection.cursor()

print("--- Analyzed tickets ---")
cursor.execute("SELECT ticket_id, category, priority, sentiment, product FROM analyzed_tickets")
for row in cursor.fetchall():
    print(row)

print()
print("--- Tickets per category ---")
cursor.execute("SELECT category, COUNT(*) FROM analyzed_tickets GROUP BY category")
for row in cursor.fetchall():
    print(row)

print()
print("--- Skipped messages ---")
cursor.execute("SELECT ticket_id, reason FROM skipped_messages")
for row in cursor.fetchall():
    print(row)

connection.close()