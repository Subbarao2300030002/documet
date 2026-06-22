import sqlite3

conn = sqlite3.connect("document_ai.db")
cursor = conn.cursor()

print("\n" + "="*80)
print("DOCUMENTS TABLE")
print("="*80)

cursor.execute("SELECT id, filename FROM documents")

for row in cursor.fetchall():
    print(f"ID: {row[0]}")
    print(f"File Name: {row[1]}")
    print("-"*80)

print("\n" + "="*80)
print("CHAT HISTORY")
print("="*80)

cursor.execute("""
SELECT id, question, answer
FROM chat_history
""")

for row in cursor.fetchall():
    print(f"\nChat ID: {row[0]}")
    print(f"Question: {row[1]}")
    print(f"Answer: {row[2]}")
    print("-"*80)

conn.close()