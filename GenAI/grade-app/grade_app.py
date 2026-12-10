import streamlit as st


# Same grading logic as Day 2
def get_grade(mark):
    if mark >= 90:
        return "A"
    elif mark >= 80:
        return "B"
    elif mark >= 70:
        return "C"
    elif mark >= 60:
        return "D"
    else:
        return "E"


st.title("Student Grade Manager")

# Streamlit reruns this whole file on every click.
# session_state keeps the list alive between reruns.
if "students" not in st.session_state:
    st.session_state.students = []

# Form to add a student (marks limited to 0-100)
with st.form("add", clear_on_submit=True):
    name = st.text_input("Name")
    mark = st.number_input("Mark", min_value=0, max_value=100, step=1)

    if st.form_submit_button("Add"):
        if name.strip() == "":
            st.error("Please enter a name.")
        else:
            st.session_state.students.append({"Name": name.strip().title(), "Mark": mark})
            st.success(f"Added {name.strip().title()}")

# Results table and class figures
students = st.session_state.students

if students:
    st.table([{"Name": s["Name"], "Mark": s["Mark"], "Grade": get_grade(s["Mark"])}
              for s in students])

    marks = [s["Mark"] for s in students]
    col1, col2, col3 = st.columns(3)
    col1.metric("Average", f"{sum(marks) / len(marks):.1f}")
    col2.metric("Highest", max(marks))
    col3.metric("Lowest", min(marks))
else:
    st.info("No students yet. Add one above.")