import psycopg2

POSTGRES_HOST = "ep-delicate-hill-aderyqeu-pooler.c-2.us-east-1.aws.neon.tech"
POSTGRES_PORT = "5432"
POSTGRES_DB = "neondb"
POSTGRES_USER = "neondb_owner"
POSTGRES_PASSWORD = "npg_r8LV0GJsOxEm"

def check_schema():
    conn = psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        database=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        sslmode="require"
    )
    with open("schema_output.txt", "w") as f:
        with conn.cursor() as cur:
            f.write("--- Columns in attendance_logs ---\n")
            cur.execute("""
                SELECT column_name, data_type, is_nullable, column_default 
                FROM information_schema.columns 
                WHERE table_name = 'attendance_logs' 
                ORDER BY ordinal_position
            """)
            for r in cur.fetchall():
                f.write(f"Column: {r[0]} | Type: {r[1]} | Nullable: {r[2]} | Default: {r[3]}\n")
                
            f.write("\n--- Constraints/Indexes in attendance_logs ---\n")
            cur.execute("""
                SELECT conname, pg_get_constraintdef(c.oid)
                FROM pg_constraint c
                JOIN pg_namespace n ON n.oid = c.connamespace
                WHERE conrelid = 'attendance_logs'::regclass
            """)
            for r in cur.fetchall():
                f.write(f"Constraint: {r[0]} | Def: {r[1]}\n")
    conn.close()
    print("Schema written to schema_output.txt")

if __name__ == "__main__":
    check_schema()
