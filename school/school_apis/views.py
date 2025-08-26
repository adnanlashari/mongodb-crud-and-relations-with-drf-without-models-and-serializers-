import json

from bson import ObjectId
from django.shortcuts import render
from pymongo import MongoClient
from rest_framework import status
from rest_framework.response import Response

from rest_framework.views import APIView


# Create your views here.

client=MongoClient('mongodb://localhost:27017/')
db=client['testdb1']

teacher=db['teacher']
student=db['student']
courses=db['courses']
result=db['result']

class TeacherAPIView(APIView):

    def get(self, request, id=None):
        if id:
            data = teacher.find_one({'_id': ObjectId(id)})
            if not data:
                return Response({"error": "Teacher not found"}, status=404)

            json_data = json.loads(json.dumps(data, default=str))

            courses_data = list(courses.find({'teacher_id': json_data['_id']}))
            crs_json = json.loads(json.dumps(courses_data, default=str))
            course_obj_ids = [cid['_id'] for cid in crs_json]
            std_data = list(student.find({"course_id": {"$in": course_obj_ids}}))
            students = json.loads(json.dumps(std_data, default=str))
            json_data['students'] = students
            return Response(json_data)

        else:
            data = list(teacher.find({}))
            json_data = json.loads(json.dumps(data, default=str))

            result = []
            for i in json_data:
                courses_data = list(courses.find({'teacher_id': i['_id']}))
                crs_json = json.loads(json.dumps(courses_data, default=str))
                course_obj_ids = [cid['_id'] for cid in crs_json]
                std_data = list(student.find({"course_id": {"$in": course_obj_ids}}))
                students = json.loads(json.dumps(std_data, default=str))
                i['students'] = students
                result.append(i)
            return Response(result)


    def post(self,request):
        data=request.data

        if teacher.find_one({"name": data.get("name")}):
            return Response(
                {"error": "A teacher with this name already exists"},
                status=status.HTTP_400_BAD_REQUEST
            )


        result = teacher.insert_one(data)

        data['id'] = str(result.inserted_id)
        # data.pop('_id', None)
        data = {k: v for k, v in data.items() if k not in ['_id']}

        return Response(data,status=status.HTTP_201_CREATED)

    def put(self,request,id):
        data = request.data
        result = teacher.update_one({'_id':ObjectId(id)},{'$set':data})

        if result.matched_count:
            t = teacher.find_one({'_id':ObjectId(id)})
            json_data = json.loads(json.dumps(t, default=str))
            return Response(json_data)

        else:
            return Response({'error':'teacher not found'},status=status.HTTP_404_NOT_FOUND)

    def delete(self,request,id):
        result = teacher.delete_one({'_id':ObjectId(id)})
        if result.deleted_count:
            return Response({'message':'teacher deleted successfully'},status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({'error':'No teacher of this id in database'},status=status.HTTP_404_NOT_FOUND)


class StudentAPIView(APIView):

    def get(self,request,id=None):

        if id:
            t = student.find_one({'_id':ObjectId(id)})
            if t:
                json_data = json.loads(json.dumps(t, default=str))
                courses_ids = json_data.get('course_id', [])
                course_obj_ids = [ObjectId(cid) for cid in courses_ids if ObjectId.is_valid(cid)]
                courses_data = list(courses.find({"_id": {"$in": course_obj_ids}}))

                # json_data.pop('course_id',None)
                json_data = {k: v for k, v in json_data.items() if k not in ['course_id']}
                crs_json_data = json.loads(json.dumps(courses_data, default=str))

                # courses_details = []

                for course in crs_json_data:
                    # crs_json_data = json.loads(json.dumps(course, default=str))

                    teacher_id = course.get('teacher_id')
                    if teacher_id and ObjectId.is_valid(teacher_id):
                        teacher_data = teacher.find_one({'_id': ObjectId(teacher_id)})

                        if teacher_data:
                            course['teacher'] = json.loads(json.dumps(teacher_data, default=str))


                    course.pop('teacher_id', None)
                    # course = {k:v for k,v in course.items() if k not in ['teacher_id']}



                json_data['course_details'] = crs_json_data

                return Response(json_data)
            else:
                return Response({'error':'Student does not found '},status=status.HTTP_404_NOT_FOUND)

        else:
            data = list(student.find({}))
            json_data = json.loads(json.dumps(data, default=str))

            result = []
            for i in json_data:
                courses_ids = i.get('course_id', [])
                course_obj_ids = [ObjectId(cid) for cid in courses_ids if ObjectId.is_valid(cid)]
                courses_data = list(courses.find({"_id": {"$in": course_obj_ids}}))
                crs_json_data = json.loads(json.dumps(courses_data, default=str))

                # courses_details=[]
                for course in crs_json_data:
                        # crs_json_data = json.loads(json.dumps(course, default=str))

                        teacher_id = course.get('teacher_id')
                        if teacher_id and ObjectId.is_valid(teacher_id):
                            teacher_data = teacher.find_one({'_id': ObjectId(teacher_id)})

                            if teacher_data:
                                course['teacher'] = json.loads(json.dumps(teacher_data, default=str))

                        course.pop('teacher_id', None)

                i['course_details'] = crs_json_data
                i.pop('course_id',None)


                result.append(i)
            return Response(result)

    def post(self,request):

        data=request.data

        if student.find_one({"name":data.get("name")}):
            return Response({"error":"this student name already exists"},status=status.HTTP_404_NOT_FOUND)







        courses_id = data.get('courses_id', [])
        for cid in courses_id:
            if not courses.find_one({'_id': ObjectId(cid)}):
                return Response({"error": f"invalid course_id : {cid}"}, status=status.HTTP_400_BAD_REQUEST)

        result=student.insert_one(data)
        data['id']=str(result.inserted_id)
        data.pop('_id',None)

        return Response(data,status=status.HTTP_201_CREATED)

    def put(self,request,id):
        data=request.data

        result=student.update_one({'_id':ObjectId(id)},{'$set':data})
        if result.matched_count:
            t=student.find_one({'_id':ObjectId(id)})
            json_data = json.loads(json.dumps(t, default=str))
            return Response(json_data)

        else:
            return Response({'error':'No student found with this id'},status=status.HTTP_404_NOT_FOUND)

    def delete(self,request,id=None):
        result=student.delete_one({'_id':ObjectId(id)})

        if result.deleted_count:
            return Response({'message':'student deleted successfully'},status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({'error':'No such student found there'},status=status.HTTP_404_NOT_FOUND)


class CoursesAPIView(APIView):

    def get(self,request,id=None):
        if id:
            t=courses.find_one({'_id':ObjectId(id)})
            if t:
                t = json.loads(json.dumps(t, default=str))

                if 'teacher_id' in t:
                    teacher_data=teacher.find_one({'_id':ObjectId(t['teacher_id'])})
                    if teacher_data:
                        teacher_data = json.loads(json.dumps(teacher_data, default=str))
                        t['teacher']=teacher_data
                        t.pop('teacher_id',None)
                    else:
                        t['teacher']=None

                return Response(t)
            else:
                return Response({'error':'course does not found '},status=status.HTTP_404_NOT_FOUND)

        else:
            data = list(courses.find({}))
            json_data = json.loads(json.dumps(data, default=str))
            result = []
            for i in json_data:


                teacher_id=i.get('teacher_id')
                if teacher_id and ObjectId.is_valid(teacher_id):

                    teacher_data=teacher.find_one({'_id':ObjectId(teacher_id)})
                    if teacher_data:
                        tchr_json_data=json.loads(json.dumps(teacher_data,default=str))
                        i['teacher_detail']=tchr_json_data
                        i.pop('teacher_id',None)


                result.append(i)
            return Response(result)

    def post(self,request):

        data=request.data

        if courses.find_one({"name":data.get("name")}):
            return Response({"error":"this course name already exists"},status=status.HTTP_404_NOT_FOUND)

        teacher_id=data.get('teacher_id')
        if teacher_id:
            if not teacher.find_one({'_id':ObjectId(teacher_id)}):
                return Response({'error':'invalid teacher id'},status=status.HTTP_400_BAD_REQUEST)



        result=courses.insert_one(data)
        data['id']=str(result.inserted_id)
        data.pop('_id',None)

        return Response(data,status=status.HTTP_201_CREATED)

    def put(self,request,id):
        data=request.data

        result=courses.update_one({'_id':ObjectId(id)},{'$set':data})
        if result.matched_count:
            t=courses.find_one({'_id':ObjectId(id)})
            json_data = json.loads(json.dumps(t, default=str))
            return Response(json_data)

        else:
            return Response({'error':'No course found with this id'},status=status.HTTP_404_NOT_FOUND)

    def delete(self,request,id=None):
        result=courses.delete_one({'_id':ObjectId(id)})

        if result.deleted_count:
            return Response({'message':'course deleted successfully'},status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({'error':'No such course found there'},status=status.HTTP_404_NOT_FOUND)


class ResultApiView(APIView):
    def get(self, request, id=None):
        def grade(percent):
            if percent >= 80:
                return 'A+'
            elif percent >= 70:
                return 'A'
            elif percent >= 60:
                return 'B'
            elif percent >= 50:
                return 'C'
            elif percent >= 40:
                return 'D'
            else:
                return 'Fail'

        try:
            if id:
                r = result.find_one({'student_id':id})
                if r:
                    r = json.loads(json.dumps(r, default=str))

                    # if 'student_id' in r:
                    #     student_data = student.find_one({'_id': ObjectId(r['student_id'])})
                        # if student_data:
                        #     student_data = json.loads(json.dumps(student_data, default=str))
                            # r['student'] = student_data['id']
                            # r.pop('student_id', None)
                        # else:
                        #     r['student'] = None

                    total_marks = len([int(v) for v in r.values() if str(v).isdigit()]) * 100
                    s = sum(int(v) for v in r.values() if str(v).isdigit())
                    percent = (s / total_marks * 100) if total_marks > 0 else 0

                    return Response({
                        **r,
                        'total_marks': total_marks,
                        'obtain_marks': s,
                        'percentage': percent,
                        'grade': grade(percent)
                    })
                else:
                    return Response({'error': 'no result for this student id'}, status=status.HTTP_404_NOT_FOUND)
            else:
                res = list(result.find({}))
                if not res:
                    return Response({'error': 'no results found'}, status=status.HTTP_404_NOT_FOUND)

                json_data = []
                for r in res:
                    r = json.loads(json.dumps(r, default=str))

                    # if 'student_id' in r:
                    #     student_data = student.find_one({'_id': ObjectId(r['student_id'])})
                    #     if student_data:
                    #         student_data = json.loads(json.dumps(student_data, default=str))
                    #         r['student'] = student_data['name']
                    #         r.pop('student_id', None)
                    #     else:
                    #         r['student'] = None

                    total_marks = len([int(v) for v in r.values() if str(v).isdigit()]) * 100
                    s = sum(int(v) for v in r.values() if str(v).isdigit())
                    percent = (s / total_marks * 100) if total_marks > 0 else 0
                    json_data.append({
                        **r,
                        'total_marks': total_marks,
                        'obtain_marks': s,
                        'percentage': percent,
                        'grade': grade(percent)
                    })
                return Response(json_data)

        except Exception as e:
            return Response({'error': 'internal server'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self,request):
        data = request.data
        if result.find_one({'student_id':data.get('student_id')}):
            return Response({'error':'result of this student already exists'},status = status.HTTP_404_NOT_FOUND)

        student_id = data.get('student_id')
        if student_id:
            if not student.find_one({'_id':ObjectId(student_id)}):
                return Response({'error':'invalid student id'},status = status.HTTP_404_NOT_FOUND)

        res=result.insert_one(data)
        data['_id'] = str(res.inserted_id)
        data.pop('_id',None)

        return Response(data,status = status.HTTP_201_CREATED)

    def put(self,request,id=None):
        data=request.data
        res=result.update_one({'_id':ObjectId(id)},{'$set':data})

        if res.matched_count:
            t=result.find_one({'_id':ObjectId(id)})
            json_data = json.loads(json.dumps(t,default=str))
            return Response(json_data)

        else:
            return Response({'error':'invalid result id'},status = status.HTTP_404_NOT_FOUND)


    def delete(self,request,id=None):
        res=result.delete_one({'_id':ObjectId(id)})

        if res.deleted_count:
            return Response({'message':'result deleted successfully'},status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({'error':'No such result found there'},status=status.HTTP_404_NOT_FOUND)

