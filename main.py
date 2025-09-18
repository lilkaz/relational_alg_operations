class Table:
    def __init__(self, name, columns, rows):
        self.name = name
        self.columns = columns
        self.rows = rows

    def print_rows(self):
        print(f"Table: {self.name}")
        print("Columns", self.columns)
        print("Rows:")
        for row in self.rows:
            print(row)


#selection
def select(table, condition):
    new_table = []
    for i in table.rows:
        if condition(i):
            new_table.append(i)

    return Table(table.name + "_selected", table.columns, new_table)


#projection
def project(table, attribute):
    new_table = []

    for row in table.rows:
        new_row = {}
        for val in attribute:
            new_row[val] = row[val]
        new_table.append(new_row)
    
    return Table(table.name + "_projected", attribute, new_table)



#join
def join(table1, table2, left_on=None, right_on=None):
    new_columns = table1.columns + table2.columns
    new_rows = []

    for row1 in table1.rows:
        for row2 in table2.rows:
            
            if left_on and right_on:
                if row1[left_on] != row2[right_on]:
                    continue
            
            # Combine rows
            combined_row = {}
            for col in table1.columns:
                combined_row[col] = row1[col]
            for col in table2.columns:
                combined_row[col] = row2[col]
            
            new_rows.append(combined_row)

    return Table(table1.name + "_join_" + table2.name, new_columns, new_rows)
      



#union
def union(table1, table2):
    #case 1
    if table1.columns == table2.columns:
        new_table = []

        for row in table1.rows:
            new_table.append(row)

        for row in table2.rows:
            row_exists = False
            
            for existing_row in new_table:
                if existing_row == row:
                    row_exists = True
                    break

            if not row_exists:
                new_table.append(row)

        return Table(table1.name + " _union_" + table2.name, table1.columns, new_table)
    
    #case2
    if len(table1.columns) == 1 and len(table2.columns) == 1:
        common_col = table1.columns[0]
        col1 = table1.columns[0]
        col2 = table2.columns[0]

        new_table = []

        for row in table1.rows:
            new_row = {}
            value = row[col1]
            new_row[common_col] = value
            new_table.append(new_row)

        for row in table2.rows:
            candidate = {}
            value = row[col2]
            candidate[common_col] = value

            exists = False
            for existing_row in new_table:
                if existing_row == candidate:
                    exists = True
                    break
            if not exists:
                new_table.append(candidate)

        return Table(table1.name + " _union_" + table2.name, [common_col], new_table)
    
    raise ValueError("Not compactable structure")


def intersect(table1, table2):
    #case1
    new_table = []

    if table1.columns == table2.columns:
        for row in table1.rows:
            for row2 in table2.rows:
                if row == row2:
                    if row not in new_table:
                        new_table.append(row)
        return Table(table1.name + "_intersect_" + table2.name, table1.columns, new_table)

    #case2
    if len(table1.columns) == 1 and len(table2.columns) == 1:
        common_col = table1.columns[0]
        col1 = table1.columns[0]
        col2 = table2.columns[0]

        new_rows = []
        for row1 in table1.rows:
            for row2 in table2.rows:
                if row1[col1] == row2[col2]:
                    candidate = {common_col: row1[col1]}
                    if candidate not in new_rows:
                        new_rows.append(candidate)

        return Table(table1.name + "_intersect_" + table2.name, [common_col], new_rows)

    
    raise ValueError("Schemas are not compatible for intersection")


def minus(table1, table2):
    #case1
    if table1.columns == table2.columns:
        new_table = []
        for row1 in table1.rows:
            exists_in_table2 = False
            for row2 in table2.rows:
                if row1 == row2:
                    exists_in_table2 = True
                    break
            if not exists_in_table2:
                new_table.append(row1)
        return Table(table1.name + "_minus_" + table2.name, table1.columns, new_table)

    #case2
    if len(table1.columns) == 1 and len(table2.columns) == 1:
        col1 = table1.columns[0]
        col2 = table2.columns[0]
        new_table = []
        for row1 in table1.rows:
            exists_in_table2 = False
            for row2 in table2.rows:
                if row1[col1] == row2[col2]:
                    exists_in_table2 = True
                    break
            if not exists_in_table2:
                new_table.append({col1: row1[col1]})
        return Table(table1.name + "_minus_" + table2.name, [col1], new_table)

    
    raise ValueError("Schemas are not compatible for minus")




if __name__ == "__main__":
    Student = Table(
        "Student",
        ["ID", "Name", "Age", "Major"],
        [
            {"ID": 1, "Name": "Alice", "Age": 20, "Major": "Computer Science"},
            {"ID": 2, "Name": "Bob", "Age": 22, "Major":"Physics"},
            {"ID": 3, "Name": "Charlie", "Age": 21, "Major":"Mathematics"}
        ]
    )

    GraduateStudent = Table(
        "GraduateStudent",
        ["ID", "Name", "Age", "Major", "Thesis"],
        [
            {"ID": 4, "Name": "Diana", "Age": 24, "Major": "Computer Science", "Thesis": "Comp. Engineer in Healthcare"},
            {"ID": 2, "Name": "Bob", "Age": 22, "Major":"Physics", "Thesis": "Quantum"},
            {"ID": 6, "Name": "Fiona", "Age": 23, "Major": "Mathematics", "Thesis": "Topology and Geometry"}
        ]
    )


    Courses = Table(
        "Courses",
        ["CourseID", "CourseName", "Professor"],
        [
            {"CourseID": 1, "CourseName": "Databases", "Professor": "Dr. Smith"},
            {"CourseID": 2, "CourseName": "Quantum Physics", "Professor": "Dr. Doe"},
            {"CourseID": 3, "CourseName": "Calculus", "Professor": "Dr. White"}
        ]
    )

    Enrollment = Table(
        "Courses",
        ["StudentID", "CourseID"],
        [
            {"StudentID": 1, "CourseID": "C101"},
            {"StudentID": 2, "CourseID": "C102"},
            {"StudentID": 3, "CourseID": "C103"}
        ]
    )

    #selection
    print("\n\nNames of students over 21")
    sel_over = select(Student, lambda r: r["Age"] >= 21)
    sel_over.print_rows()

    #selection
    print("\n\nNames of students major - Comp Science")
    sel_name = select(Student, lambda r: r["Major"] == "Computer Science")
    sel_name.print_rows()


    #projection
    print("\n\nStudent - Names")
    proj_name = project(Student, ["Name"])
    proj_name.print_rows()


    #join
    print("\n\nStudent joined with Courses")
    result = join(Student, Enrollment, left_on="ID", right_on="StudentID")
    result.print_rows()

    
    #union
    print("\n\nStudent name union with Courses Professor")
    proj_students = project(Student, ["Name"])
    proj_profs =project(Courses, ["Professor"])

    union_table = union(proj_students, proj_profs)
    union_table.print_rows()


    #intersect
    print("\n\nStudent intersect with GraduateStudent")
    proj_student_items = project(Student, ["ID", "Name", "Age", "Major"])
    proj_grad_students = project(GraduateStudent, ["ID", "Name", "Age", "Major"])

    intersected_table = intersect(proj_student_items, proj_grad_students)
    intersected_table.print_rows()


    #minus
    print("\n\nStudent minus the GraduateStudents")
    minus_table = minus(proj_student_items, proj_grad_students)
    minus_table.print_rows()




    