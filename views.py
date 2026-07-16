import json
from datetime import datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from db import (
    students_col,
    exams_col,
    questions_col,
    submissions_col,
    results_col,
    get_next_id,
)

# Utility Helpers
def get_json_data(request):
    """Safely extracts JSON payload from request body."""
    try:
        return json.loads(request.body)
    except Exception:
        return {}

def serialize_doc(doc):
    """Converts MongoDB BSON document to a JSON-serializable dictionary."""
    if not doc:
        return None
    doc = dict(doc)
    if '_id' in doc:
        doc['_id'] = str(doc['_id'])
    return doc

def serialize_list(cursor):
    """Serializes a MongoDB cursor query result to a list of dicts."""
    return [serialize_doc(d) for d in cursor]

def try_int(val):
    """Converts a value to an integer if possible, otherwise returns it as-is."""
    try:
        return int(val)
    except (ValueError, TypeError):
        return val

# ==================== STUDENT VIEWS ====================

@csrf_exempt
def add_student(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)
    
    data = get_json_data(request)
    if not data.get('full_name') or not data.get('email') or not data.get('password'):
        return JsonResponse({'error': 'Name, email, and password are required'}, status=400)
    
    # Auto-generate student_id if not present
    student_id = try_int(data.get('student_id')) or get_next_id(students_col, 'student_id', 101)
    
    # Check if student with same email or student_id already exists
    if students_col.find_one({'$or': [{'student_id': student_id}, {'email': data['email']}]}):
        return JsonResponse({'error': 'Student with this ID or Email already exists'}, status=400)
    
    student_doc = {
        'student_id': student_id,
        'full_name': data.get('full_name'),
        'email': data.get('email'),
        'phone': data.get('phone', ''),
        'college': data.get('college', ''),
        'password': data.get('password'),
    }
    
    students_col.insert_one(student_doc)
    return JsonResponse(serialize_doc(student_doc), status=201)

@csrf_exempt
def get_students(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Only GET method is allowed'}, status=405)
    
    students = serialize_list(students_col.find())
    return JsonResponse(students, safe=False)

@csrf_exempt
def update_student(request, id):
    if request.method != 'PUT':
        return JsonResponse({'error': 'Only PUT method is allowed'}, status=405)
    
    data = get_json_data(request)
    student_id = try_int(id)
    
    student = students_col.find_one({'student_id': student_id})
    if not student:
        return JsonResponse({'error': 'Student not found'}, status=404)
    
    update_fields = {}
    for key in ['full_name', 'email', 'phone', 'college', 'password']:
        if key in data:
            update_fields[key] = data[key]
            
    if update_fields:
        students_col.update_one({'student_id': student_id}, {'$set': update_fields})
        
    updated_student = students_col.find_one({'student_id': student_id})
    return JsonResponse(serialize_doc(updated_student))

@csrf_exempt
def delete_student(request, id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Only DELETE method is allowed'}, status=405)
    
    student_id = try_int(id)
    student = students_col.find_one({'student_id': student_id})
    if not student:
        return JsonResponse({'error': 'Student not found'}, status=404)
    
    students_col.delete_one({'student_id': student_id})
    return JsonResponse({'message': f'Student {student_id} successfully deleted'})


# ==================== EXAMINATION VIEWS ====================

@csrf_exempt
def add_exam(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)
    
    data = get_json_data(request)
    if not data.get('exam_title') or not data.get('subject'):
        return JsonResponse({'error': 'Exam title and subject are required'}, status=400)
    
    exam_id = try_int(data.get('exam_id')) or get_next_id(exams_col, 'exam_id', 201)
    
    # Check duplicate
    if exams_col.find_one({'$or': [{'exam_id': exam_id}, {'exam_title': data['exam_title']}]}):
        return JsonResponse({'error': 'Exam with this ID or Title already exists'}, status=400)
        
    exam_doc = {
        'exam_id': exam_id,
        'exam_title': data.get('exam_title'),
        'subject': data.get('subject'),
        'duration': try_int(data.get('duration', 60)),
        'total_marks': try_int(data.get('total_marks', 100)),
        'exam_date': data.get('exam_date', datetime.now().strftime('%Y-%m-%d')),
    }
    
    exams_col.insert_one(exam_doc)
    return JsonResponse(serialize_doc(exam_doc), status=201)

@csrf_exempt
def get_exams(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Only GET method is allowed'}, status=405)
    
    exams = serialize_list(exams_col.find())
    return JsonResponse(exams, safe=False)

@csrf_exempt
def update_exam(request, id):
    if request.method != 'PUT':
        return JsonResponse({'error': 'Only PUT method is allowed'}, status=405)
    
    data = get_json_data(request)
    exam_id = try_int(id)
    
    exam = exams_col.find_one({'exam_id': exam_id})
    if not exam:
        return JsonResponse({'error': 'Exam not found'}, status=404)
    
    update_fields = {}
    for key in ['exam_title', 'subject', 'duration', 'total_marks', 'exam_date']:
        if key in data:
            if key in ['duration', 'total_marks']:
                update_fields[key] = try_int(data[key])
            else:
                update_fields[key] = data[key]
                
    if update_fields:
        exams_col.update_one({'exam_id': exam_id}, {'$set': update_fields})
        
    updated_exam = exams_col.find_one({'exam_id': exam_id})
    return JsonResponse(serialize_doc(updated_exam))

@csrf_exempt
def delete_exam(request, id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Only DELETE method is allowed'}, status=405)
    
    exam_id = try_int(id)
    exam = exams_col.find_one({'exam_id': exam_id})
    if not exam:
        return JsonResponse({'error': 'Exam not found'}, status=404)
    
    exams_col.delete_one({'exam_id': exam_id})
    return JsonResponse({'message': f'Exam {exam_id} successfully deleted'})


# ==================== QUESTION VIEWS ====================

@csrf_exempt
def add_question(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)
    
    data = get_json_data(request)
    required = ['exam_title', 'question', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_answer', 'marks']
    for field in required:
        if field not in data:
            return JsonResponse({'error': f'{field} is required'}, status=400)
            
    question_id = try_int(data.get('question_id')) or get_next_id(questions_col, 'question_id', 301)
    
    if questions_col.find_one({'question_id': question_id}):
        return JsonResponse({'error': 'Question with this ID already exists'}, status=400)
        
    question_doc = {
        'question_id': question_id,
        'exam_title': data.get('exam_title'),
        'question': data.get('question'),
        'option_a': data.get('option_a'),
        'option_b': data.get('option_b'),
        'option_c': data.get('option_c'),
        'option_d': data.get('option_d'),
        'correct_answer': data.get('correct_answer'),
        'marks': try_int(data.get('marks', 5)),
    }
    
    questions_col.insert_one(question_doc)
    return JsonResponse(serialize_doc(question_doc), status=201)

@csrf_exempt
def get_questions(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Only GET method is allowed'}, status=405)
    
    exam_title = request.GET.get('exam_title')
    query = {}
    if exam_title:
        query['exam_title'] = exam_title
        
    questions = serialize_list(questions_col.find(query))
    return JsonResponse(questions, safe=False)

@csrf_exempt
def update_question(request, id):
    if request.method != 'PUT':
        return JsonResponse({'error': 'Only PUT method is allowed'}, status=405)
    
    data = get_json_data(request)
    q_id = try_int(id)
    
    question = questions_col.find_one({'question_id': q_id})
    if not question:
        return JsonResponse({'error': 'Question not found'}, status=404)
        
    update_fields = {}
    for key in ['exam_title', 'question', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_answer', 'marks']:
        if key in data:
            if key == 'marks':
                update_fields[key] = try_int(data[key])
            else:
                update_fields[key] = data[key]
                
    if update_fields:
        questions_col.update_one({'question_id': q_id}, {'$set': update_fields})
        
    updated_q = questions_col.find_one({'question_id': q_id})
    return JsonResponse(serialize_doc(updated_q))

@csrf_exempt
def delete_question(request, id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Only DELETE method is allowed'}, status=405)
    
    q_id = try_int(id)
    question = questions_col.find_one({'question_id': q_id})
    if not question:
        return JsonResponse({'error': 'Question not found'}, status=404)
        
    questions_col.delete_one({'question_id': q_id})
    return JsonResponse({'message': f'Question {q_id} successfully deleted'})


# ==================== SUBMISSION VIEWS ====================

@csrf_exempt
def add_submission(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)
    
    data = get_json_data(request)
    if not data.get('student_name') or not data.get('exam_title'):
        return JsonResponse({'error': 'Student name and exam title are required'}, status=400)
        
    submission_id = try_int(data.get('submission_id')) or get_next_id(submissions_col, 'submission_id', 401)
    
    if submissions_col.find_one({'submission_id': submission_id}):
        return JsonResponse({'error': 'Submission with this ID already exists'}, status=400)
        
    sub_doc = {
        'submission_id': submission_id,
        'student_name': data.get('student_name'),
        'exam_title': data.get('exam_title'),
        'submitted_answers': data.get('submitted_answers', ''),
        'score': try_int(data.get('score', 0)),
        'submitted_at': data.get('submitted_at', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
    }
    
    submissions_col.insert_one(sub_doc)
    return JsonResponse(serialize_doc(sub_doc), status=201)

@csrf_exempt
def get_submissions(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Only GET method is allowed'}, status=405)
    
    student_name = request.GET.get('student_name')
    exam_title = request.GET.get('exam_title')
    query = {}
    if student_name:
        query['student_name'] = student_name
    if exam_title:
        query['exam_title'] = exam_title
        
    submissions = serialize_list(submissions_col.find(query))
    return JsonResponse(submissions, safe=False)

@csrf_exempt
def update_submission(request, id):
    if request.method != 'PUT':
        return JsonResponse({'error': 'Only PUT method is allowed'}, status=405)
    
    data = get_json_data(request)
    sub_id = try_int(id)
    
    submission = submissions_col.find_one({'submission_id': sub_id})
    if not submission:
        return JsonResponse({'error': 'Submission not found'}, status=404)
        
    update_fields = {}
    for key in ['student_name', 'exam_title', 'submitted_answers', 'score', 'submitted_at']:
        if key in data:
            if key == 'score':
                update_fields[key] = try_int(data[key])
            else:
                update_fields[key] = data[key]
                
    if update_fields:
        submissions_col.update_one({'submission_id': sub_id}, {'$set': update_fields})
        
    updated_sub = submissions_col.find_one({'submission_id': sub_id})
    return JsonResponse(serialize_doc(updated_sub))

@csrf_exempt
def delete_submission(request, id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Only DELETE method is allowed'}, status=405)
    
    sub_id = try_int(id)
    submission = submissions_col.find_one({'submission_id': sub_id})
    if not submission:
        return JsonResponse({'error': 'Submission not found'}, status=404)
        
    submissions_col.delete_one({'submission_id': sub_id})
    return JsonResponse({'message': f'Submission {sub_id} successfully deleted'})


# ==================== RESULT VIEWS ====================

@csrf_exempt
def add_result(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)
    
    data = get_json_data(request)
    if not data.get('student_name') or not data.get('exam_title'):
        return JsonResponse({'error': 'Student name and exam title are required'}, status=400)
        
    result_id = try_int(data.get('result_id')) or get_next_id(results_col, 'result_id', 501)
    
    if results_col.find_one({'result_id': result_id}):
        return JsonResponse({'error': 'Result with this ID already exists'}, status=400)
        
    res_doc = {
        'result_id': result_id,
        'student_name': data.get('student_name'),
        'exam_title': data.get('exam_title'),
        'total_marks': try_int(data.get('total_marks', 100)),
        'obtained_marks': try_int(data.get('obtained_marks', 0)),
        'percentage': float(data.get('percentage', 0.0)),
        'result_status': data.get('result_status', 'Fail'),
    }
    
    results_col.insert_one(res_doc)
    return JsonResponse(serialize_doc(res_doc), status=201)

@csrf_exempt
def get_results(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Only GET method is allowed'}, status=405)
    
    student_name = request.GET.get('student_name')
    exam_title = request.GET.get('exam_title')
    query = {}
    if student_name:
        query['student_name'] = student_name
    if exam_title:
        query['exam_title'] = exam_title
        
    results = serialize_list(results_col.find(query))
    return JsonResponse(results, safe=False)

@csrf_exempt
def update_result(request, id):
    if request.method != 'PUT':
        return JsonResponse({'error': 'Only PUT method is allowed'}, status=405)
    
    data = get_json_data(request)
    res_id = try_int(id)
    
    result = results_col.find_one({'result_id': res_id})
    if not result:
        return JsonResponse({'error': 'Result not found'}, status=404)
        
    update_fields = {}
    for key in ['student_name', 'exam_title', 'total_marks', 'obtained_marks', 'percentage', 'result_status']:
        if key in data:
            if key in ['total_marks', 'obtained_marks']:
                update_fields[key] = try_int(data[key])
            elif key == 'percentage':
                update_fields[key] = float(data[key])
            else:
                update_fields[key] = data[key]
                
    if update_fields:
        results_col.update_one({'result_id': res_id}, {'$set': update_fields})
        
    updated_res = results_col.find_one({'result_id': res_id})
    return JsonResponse(serialize_doc(updated_res))

@csrf_exempt
def delete_result(request, id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Only DELETE method is allowed'}, status=405)
    
    res_id = try_int(id)
    result = results_col.find_one({'result_id': res_id})
    if not result:
        return JsonResponse({'error': 'Result not found'}, status=404)
        
    results_col.delete_one({'result_id': res_id})
    return JsonResponse({'message': f'Result {res_id} successfully deleted'})
