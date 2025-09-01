from fastapi import FastAPI, Path, HTTPException, Query
import json
from fastapi.responses import JSONResponse

app = FastAPI() # creating an object(instance) of the class

# helper function to retrieve the data from the database
def load_data():
    with open('students_db.json','r') as f :
        data=json.load(f)
    return data

def save_data(data):
    with open('students_db.json','w') as f :
        json.dump(data, f)

# creating an end point 
@app.get("/") # defining route to our end point
def hello(): # defining function of our end point
    return {'message':'Student Management API'}

# creating another end point
@app.get("/about")
def intro():
    return {'message':"A fully functional api to manage student records."}

@app.get("/view")
def view():
    data = load_data() # fetch data from the database
    return data

# using path parameter
@app.get("/student/{roll_no}")
def view_student(roll_no: str = Path(..., description= 'roll no of student in the Database', example= '1')):
    # load all the students
    data= load_data()

    # checking whether roll_no is present or not in database
    if roll_no in data :
        return data[roll_no ]
    # else :
    #     return {'error': 'student not found'}
    raise HTTPException(status_code= 404, detail='Student not found.')

# using query parameter
@app.get("/sort")
def sort_students(sort_by: str = Query(..., description='sort students on the basis of height and weight'),
                  order: str = Query('asc', description='sort in asc or desc order')):
    
    valid_fields=['height_cm', 'weight_kg']

    if sort_by not in valid_fields :
        raise HTTPException(status_code=400, detail=f'Invalid field! Select from {valid_fields} .')
    
    if order not in ['asc','desc'] :
        raise HTTPException(status_code=400, detail='Invalid order! Select betweeen ascending or descending order.')
    
    data = load_data()

    sort_order = True if order=='desc' else False
    sorted_data = sorted(data.values(), key= lambda x: x.get(sort_by, 0), reverse= sort_order)

    return sorted_data


# making a pydantic model
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Optional

class Student(BaseModel):

    roll_no : Annotated[str, Field(..., description='roll no of the student', examples=['1','2'])]
    name : Annotated[str, Field(...,description='name of the student', examples=['Tarun Asati','Harshit Sharma'] )]
    standard : Annotated[str, Field(...,description='standard of the student', examples=['5A','10C'])]
    height_cm : Annotated[float,Field(...,gt=0, description = 'height of the student in cm', examples=[137, 144])]
    weight_kg : Annotated[float, Field(..., gt=0, description='weight of the student in kg ', examples=[44.3,27])]
    address : Annotated[str, Field(...,max_length=100, description='address of the student', examples=["12, MG Road, Bhopal"])]
    father_name : Annotated[str, Field(..., description='fathers name of the student', examples=['rajesh asati', 'suman thakur'])] 

    @computed_field
    @property
    def bmi(self) -> float:
        height_m = self.height_cm/100
        bmi = round(self.weight_kg/(height_m**2),2)
        return bmi
    

# making POST end point - CREATE
@app.post('/create')
def create_student(student: Student):

    # load existing data
    data = load_data()

    # check if the student already exists
    if student.roll_no in data :
        raise HTTPException(status_code=400, detail='Student already exists in records!!')
    
    # new student add to the database
    data[student.roll_no]=student.model_dump(exclude=['roll_no']) # logic is very beautiful

    # save into json file
    save_data(data) 

    return JSONResponse(status_code=201, content={'message':'student created successfully!!'})


# making new pydantic model
class StudentUpdate(BaseModel):

    name : Annotated[Optional[str], Field(default=None,description='name of the student', examples=['Tarun Asati','Harshit Sharma'] )]
    standard : Annotated[Optional[str], Field(default=None,description='standard of the student', examples=['5A','10C'])]
    height_cm : Annotated[Optional[float],Field(default=None,gt=0, description = 'height of the student in cm', examples=[137, 144])]
    weight_kg : Annotated[Optional[float], Field(default=None, gt=0, description='weight of the student in kg ', examples=[44.3,27])]
    address : Annotated[Optional[str], Field(default=None,max_length=100, description='address of the student', examples=["12, MG Road, Bhopal"])]
    father_name : Annotated[Optional[str], Field(default=None, description='fathers name of the student', examples=['rajesh asati', 'suman thakur'])]

# making PUT end point - UPDATE
@app.put("/edit/{roll_no}")
def update_student(roll_no :str, student_update : StudentUpdate):

    data = load_data()

    if roll_no not in data :
        raise HTTPException(status_code= 404, detail='Student not found!')
    
    existing_student_info = data[roll_no]

    updated_student_info=student_update.model_dump(exclude_unset=True)

    for key,value in updated_student_info.items() :
        existing_student_info[key]= value
    
    existing_student_info['roll_no']=roll_no
    student_pydantic_object=Student(**existing_student_info)
    existing_student_info=student_pydantic_object.model_dump(exclude='roll_no')

    data[roll_no]= existing_student_info
    save_data(data)

    return JSONResponse(status_code=200, content={'message':'Student details updated successfully!!'})


# making DELETE end point - DELETE 
@app.delete("/delete/{roll_no}")
def delete_student(roll_no : str):

    data = load_data()
    if roll_no not in data :
        raise HTTPException(status_code= 404, detail='Student not exists in database!')
    
    del data[roll_no]
    save_data(data)

    return JSONResponse(status_code=200, content={'message':'Student records are deleted from the database permanently.'})

