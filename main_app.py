import streamlit as st
import sqlite3
import pandas as pd

# -----------------------------
# DATABASE
# -----------------------------
conn = sqlite3.connect("student.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll TEXT UNIQUE,
    name TEXT,
    age INTEGER,
    gender TEXT,
    course TEXT,
    marks REAL
)
""")

conn.commit()

# -----------------------------
# FUNCTIONS
# -----------------------------

def add_student(roll,name,age,gender,course,marks):
    try:
        cursor.execute("""
        INSERT INTO students
        (roll,name,age,gender,course,marks)
        VALUES(?,?,?,?,?,?)
        """,(roll,name,age,gender,course,marks))
        conn.commit()
        return True
    except:
        return False

def view_students():
    cursor.execute("SELECT * FROM students")
    return cursor.fetchall()

def delete_student(roll):
    cursor.execute("DELETE FROM students WHERE roll=?",(roll,))
    conn.commit()

def update_student(name,age,gender,course,marks,roll):
    cursor.execute("""
    UPDATE students
    SET
    name=?,
    age=?,
    gender=?,
    course=?,
    marks=?
    WHERE roll=?
    """,(name,age,gender,course,marks,roll))
    conn.commit()

def search_student(roll):
    cursor.execute("SELECT * FROM students WHERE roll=?",(roll,))
    return cursor.fetchone()

# -----------------------------
# PAGE
# -----------------------------

st.set_page_config(
    page_title="Student Record Management System",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Record Management System")

menu = [
    "Home",
    "Add Student",
    "View Students",
    "Search Student",
    "Update Student",
    "Delete Student"
]

choice = st.sidebar.selectbox("Menu",menu)

# -----------------------------
# HOME
# -----------------------------

if choice=="Home":

    st.header("Dashboard")

    data=view_students()

    total=len(data)

    if total>0:
        df=pd.DataFrame(data,columns=[
            "ID","Roll","Name","Age","Gender","Course","Marks"
        ])

        avg=df["Marks"].mean()

        col1,col2=st.columns(2)

        col1.metric("Total Students",total)
        col2.metric("Average Marks",round(avg,2))

        st.dataframe(df,use_container_width=True)

    else:
        st.info("No records available.")

# -----------------------------
# ADD
# -----------------------------

elif choice=="Add Student":

    st.header("Add Student")

    roll=st.text_input("Roll Number")

    name=st.text_input("Student Name")

    age=st.number_input("Age",18,40)

    gender=st.selectbox(
        "Gender",
        ["Male","Female","Other"]
    )

    course=st.text_input("Course")

    marks=st.number_input(
        "Marks",
        0.0,
        100.0
    )

    if st.button("Add Student"):

        if add_student(
            roll,
            name,
            age,
            gender,
            course,
            marks
        ):
            st.success("Student Added Successfully")

        else:
            st.error("Roll Number Already Exists")

# -----------------------------
# VIEW
# -----------------------------

elif choice=="View Students":

    st.header("Student Records")

    data=view_students()

    if len(data)>0:

        df=pd.DataFrame(
            data,
            columns=[
                "ID",
                "Roll",
                "Name",
                "Age",
                "Gender",
                "Course",
                "Marks"
            ]
        )

        st.dataframe(df,use_container_width=True)

        csv=df.to_csv(index=False)

        st.download_button(
            "Download CSV",
            csv,
            "students.csv",
            "text/csv"
        )

    else:
        st.warning("No Records Found")

# -----------------------------
# SEARCH
# -----------------------------

elif choice=="Search Student":

    st.header("Search Student")

    roll=st.text_input("Enter Roll Number")

    if st.button("Search"):

        result=search_student(roll)

        if result:

            st.success("Student Found")

            st.write("Roll :",result[1])
            st.write("Name :",result[2])
            st.write("Age :",result[3])
            st.write("Gender :",result[4])
            st.write("Course :",result[5])
            st.write("Marks :",result[6])

        else:

            st.error("Student Not Found")

# -----------------------------
# UPDATE
# -----------------------------

elif choice=="Update Student":

    st.header("Update Student")

    roll=st.text_input("Enter Roll Number")

    if st.button("Load Student"):

        result=search_student(roll)

        if result:

            st.session_state.student=result

        else:

            st.error("Student Not Found")

    if "student" in st.session_state:

        student=st.session_state.student

        name=st.text_input("Name",student[2])

        age=st.number_input(
            "Age",
            18,
            40,
            int(student[3])
        )

        gender=st.selectbox(
            "Gender",
            ["Male","Female","Other"],
            index=["Male","Female","Other"].index(student[4])
        )

        course=st.text_input(
            "Course",
            student[5]
        )

        marks=st.number_input(
            "Marks",
            0.0,
            100.0,
            float(student[6])
        )

        if st.button("Update"):

            update_student(
                name,
                age,
                gender,
                course,
                marks,
                roll
            )

            st.success("Student Updated Successfully")

            del st.session_state.student

# -----------------------------
# DELETE
# -----------------------------

elif choice=="Delete Student":

    st.header("Delete Student")

    roll=st.text_input("Roll Number")

    if st.button("Delete"):

        if search_student(roll):

            delete_student(roll)

            st.success("Student Deleted Successfully")

        else:

            st.error("Student Not Found")

conn.close()
