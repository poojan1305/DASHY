from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import json
import random
from datetime import datetime, timedelta
import requests
import csv
import os
from pathlib import Path

# In-memory storage for code push status (in production, use database or cache)
CODE_PUSH_STATUS = {
    'crdw': {
        'repository': 'crdw',
        'last_push_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'success'
    },
    'crdw_0': {
        'repository': 'crdw_0',
        'last_push_time': (datetime.now() - timedelta(minutes=30)).strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'success'
    },
    'crdw_compare': {
        'repository': 'crdw_compare',
        'last_push_time': (datetime.now() - timedelta(hours=2)).strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'success'
    },
}

def format_schedule_time(dt):
    """Return time formatted like '25th Dec 01:05 GMT'."""
    day = dt.day
    if 11 <= day % 100 <= 13:
        suffix = 'th'
    else:
        suffix = {1: 'st', 2: 'nd', 3: 'rd'}.get(day % 10, 'th')
    return f"{day}{suffix} {dt.strftime('%b %H:%M')} GMT"


def dashboard(request):
    """Main dashboard view"""
    context = {
        'page_title': 'Dashboard',
    }
    return render(request, 'dashboard/index.html', context)


def api_data(request):
    """API endpoint for dashboard data"""
    # Sample data - replace with your actual data source
    data = {
        'stats': {
            'total_users': 1250,
            'active_users': 892,
            'revenue': 45678,
            'orders': 234,
        },
        'chart_data': {
            'labels': [(datetime.now() - timedelta(days=i)).isoformat() for i in range(7, -1, -1)],
            'values': [random.randint(100, 1000) for _ in range(8)],
        },
        'code_push_status': list(CODE_PUSH_STATUS.values()),
    }
    return JsonResponse(data)


def format_file_size(bytes):
    """Helper function to format file size"""
    if bytes == 0:
        return '0 Bytes'
    k = 1024
    sizes = ['Bytes', 'KB', 'MB', 'GB']
    i = int(bytes.bit_length() / 10) if bytes > 0 else 0
    i = min(i, len(sizes) - 1)
    return f"{bytes / (k ** i):.2f} {sizes[i]}"


def documents_chatbot(request):
    """Documents and Chatbot page view"""
    # Documents will be loaded via API with pagination
    context = {
        'page_title': 'Documents & Chatbot',
    }
    return render(request, 'dashboard/documents_chatbot.html', context)


@csrf_exempt
def documents_api(request):
    """API endpoint for documents data with pagination"""
    if request.method == 'GET':
        try:
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Sample documents - replace with your actual document data from database
            file_types = ['pdf', 'docx', 'xlsx', 'pptx', 'txt', 'csv']
            file_names = [
                'Project Proposal', 'Meeting Notes', 'Financial Report', 'User Manual',
                'Technical Documentation', 'Presentation', 'Data Analysis', 'Research Paper',
                'Business Plan', 'Contract Agreement', 'Invoice', 'Receipt',
                'Training Material', 'Policy Document', 'Procedure Guide', 'Report Summary',
                'Budget Analysis', 'Market Research', 'Product Specification', 'System Design',
                'Code Documentation', 'API Reference', 'User Guide', 'Installation Manual',
                'Troubleshooting Guide', 'Release Notes', 'Change Log', 'Test Results',
                'Audit Report', 'Compliance Document', 'Security Assessment', 'Performance Report'
            ]
            
            all_documents = []
            for i in range(1, 101):  # 100 sample documents
                file_type = random.choice(file_types)
                file_name = random.choice(file_names)
                doc = {
                    'id': i,
                    'name': f'{file_name} {i}.{file_type}',
                    'size': random.randint(100000, 10000000),
                    'type': f'application/{file_type}',
                    'date': (datetime.now() - timedelta(days=random.randint(0, 90))).strftime('%Y-%m-%d'),
                    'url': '#',  # Replace with actual document URL
                }
                doc['size_formatted'] = format_file_size(doc['size'])
                all_documents.append(doc)
            
            # Apply search filter
            if search:
                all_documents = [doc for doc in all_documents if search in doc['name'].lower()]
            
            # Pagination
            total_records = len(all_documents)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = all_documents[start_index:end_index]
            
            response = {
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                }
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def analysis(request):
    """System Analysis page view"""
    context = {
        'page_title': 'System Analysis',
    }
    return render(request, 'dashboard/analysis.html', context)


@csrf_exempt
def analysis_api(request):
    """API endpoint for system analysis - calculates statistics from jobstreams"""
    if request.method == 'GET':
        try:
            # Get all jobstreams data from the same source as homepage
            # Reuse the ukba_jobstreams_api function to ensure consistency
            system_filter = request.GET.get('system', '')
            
            # Get jobstreams data from ukba_jobstreams_api (same data source as homepage)
            # Create a mock request to call ukba_jobstreams_api internally
            from django.test import RequestFactory
            factory = RequestFactory()
            mock_request = factory.get('/api/ukba-jobstreams/', {'system': ''})
            jobstreams_response = ukba_jobstreams_api(mock_request)
            
            # Parse the JSON response
            import json
            jobstreams_data = json.loads(jobstreams_response.content)
            jobstreams = jobstreams_data.get('jobstreams', [])
            
            # Filter by system if specified
            if system_filter:
                jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            
            # Calculate statistics by system
            system_stats = {}
            
            for js in jobstreams:
                system = js.get('system', 'Unknown')
                if system not in system_stats:
                    system_stats[system] = {
                        'waiting': 0,
                        'successful': 0,
                        'failed': 0,
                        'hold': 0,
                        'total': 0
                    }
                
                system_stats[system]['total'] += 1
                
                # Count by status
                status = js.get('status', '').lower()
                if status == 'waiting':
                    system_stats[system]['waiting'] += 1
                elif status == 'successful':
                    system_stats[system]['successful'] += 1
                elif status == 'error':
                    system_stats[system]['failed'] += 1
                
                # Count by internal status
                internal_status = js.get('internal_status', '').upper()
                if internal_status == 'HOLD':
                    system_stats[system]['hold'] += 1
            
            # Format response for charts
            systems = list(system_stats.keys())
            response = {
                'systems': systems,
                'statistics': system_stats,
                'chart_data': {
                    'labels': systems,
                    'waiting': [system_stats[s]['waiting'] for s in systems],
                    'successful': [system_stats[s]['successful'] for s in systems],
                    'failed': [system_stats[s]['failed'] for s in systems],
                    'hold': [system_stats[s]['hold'] for s in systems],
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def code_push_status_api(request):
    """API endpoint for code push status - can be updated from external code"""
    if request.method == 'GET':
        # Return current status
        status_list = list(CODE_PUSH_STATUS.values())
        return JsonResponse({
            'code_push_status': status_list,
            'timestamp': datetime.now().isoformat()
        })
    
    elif request.method == 'POST':
        # Update status from external code
        try:
            data = json.loads(request.body)
            repository = data.get('repository')
            last_push_time = data.get('last_push_time')
            status = data.get('status', 'success')
            
            if repository in CODE_PUSH_STATUS:
                CODE_PUSH_STATUS[repository]['last_push_time'] = last_push_time
                CODE_PUSH_STATUS[repository]['status'] = status
                CODE_PUSH_STATUS[repository]['updated_at'] = datetime.now().isoformat()
                
                return JsonResponse({
                    'message': f'Status updated for {repository}',
                    'status': 'success'
                })
            else:
                return JsonResponse({
                    'error': f'Repository {repository} not found',
                    'status': 'error'
                }, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e), 'status': 'error'}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def analysis(request):
    """System Analysis page view"""
    context = {
        'page_title': 'System Analysis',
    }
    return render(request, 'dashboard/analysis.html', context)


@csrf_exempt
def analysis_api(request):
    """API endpoint for system analysis - calculates statistics from jobstreams"""
    if request.method == 'GET':
        try:
            # Get all jobstreams data from the same source as homepage
            # Reuse the ukba_jobstreams_api function to ensure consistency
            system_filter = request.GET.get('system', '')
            
            # Get jobstreams data from ukba_jobstreams_api (same data source as homepage)
            # Create a mock request to call ukba_jobstreams_api internally
            from django.test import RequestFactory
            factory = RequestFactory()
            mock_request = factory.get('/api/ukba-jobstreams/', {'system': ''})
            jobstreams_response = ukba_jobstreams_api(mock_request)
            
            # Parse the JSON response
            import json
            jobstreams_data = json.loads(jobstreams_response.content)
            jobstreams = jobstreams_data.get('jobstreams', [])
            
            # Filter by system if specified
            if system_filter:
                jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            
            # Calculate statistics by system
            system_stats = {}
            
            for js in jobstreams:
                system = js.get('system', 'Unknown')
                if system not in system_stats:
                    system_stats[system] = {
                        'waiting': 0,
                        'successful': 0,
                        'failed': 0,
                        'hold': 0,
                        'total': 0
                    }
                
                system_stats[system]['total'] += 1
                
                # Count by status
                status = js.get('status', '').lower()
                if status == 'waiting':
                    system_stats[system]['waiting'] += 1
                elif status == 'successful':
                    system_stats[system]['successful'] += 1
                elif status == 'error':
                    system_stats[system]['failed'] += 1
                
                # Count by internal status
                internal_status = js.get('internal_status', '').upper()
                if internal_status == 'HOLD':
                    system_stats[system]['hold'] += 1
            
            # Format response for charts
            systems = list(system_stats.keys())
            response = {
                'systems': systems,
                'statistics': system_stats,
                'chart_data': {
                    'labels': systems,
                    'waiting': [system_stats[s]['waiting'] for s in systems],
                    'successful': [system_stats[s]['successful'] for s in systems],
                    'failed': [system_stats[s]['failed'] for s in systems],
                    'hold': [system_stats[s]['hold'] for s in systems],
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def ukba_jobstreams_api(request):
    """API endpoint for UKBA jobstreams data from TWS API"""
    if request.method == 'GET':
        try:
            # TODO: Replace this with actual TWS API call
            # Example structure for TWS API integration:
            # tws_api_url = "YOUR_TWS_API_ENDPOINT"
            # tws_headers = {
            #     "Authorization": "Bearer YOUR_TOKEN",
            #     "Content-Type": "application/json"
            # }
            # response = requests.get(tws_api_url, headers=tws_headers, params={"system": "UKBA"})
            # tws_data = response.json()
            
            # Sample data structure matching the image description
            # This will be replaced with actual TWS API response parsing
            jobstreams = [
                {
                    'status': 'Waiting',
                    'internal_status': 'HOLD',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBCMDLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=6)),
                    'not_satisfied_dependencies': 1,
                    'total_jobs': 1,
                    'success_jobs': 0
                },
                {
                    'status': 'Waiting',
                    'internal_status': 'HOLD',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBCMDD',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=5)),
                    'not_satisfied_dependencies': 1,
                    'total_jobs': 2,
                    'success_jobs': 0
                },
                {
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBDAILY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=4)),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 1
                },
                {
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBDLYDT',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=3)),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 3,
                    'success_jobs': 3
                },
                {
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBOTM',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=2)),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 2,
                    'success_jobs': 2
                },
                {
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBWEEKLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=1)),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 1
                },
                {
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBMONTHLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now()),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 1
                },
                {
                    'status': 'Error',
                    'internal_status': 'ABEND',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBERROR1',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=7)),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 2,
                    'success_jobs': 0
                },
                {
                    'status': 'Error',
                    'internal_status': 'ABEND',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBERROR2',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=8)),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 0
                },
                # ALS System jobstreams
                {
                    'system': 'ALS',
                    'status': 'Waiting',
                    'internal_status': 'HOLD',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSCMDLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=5)),
                    'not_satisfied_dependencies': 1,
                    'total_jobs': 1,
                    'success_jobs': 0
                },
                {
                    'system': 'ALS',
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSDAILY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=4)),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 2,
                    'success_jobs': 2
                },
                {
                    'system': 'ALS',
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSDLYDT',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=3)),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 1
                },
                {
                    'system': 'ALS',
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSOTM',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=2)),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 3,
                    'success_jobs': 3
                },
                {
                    'system': 'ALS',
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSWEEKLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=1)),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 1
                },
                {
                    'system': 'ALS',
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSMONTHLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now()),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 2,
                    'success_jobs': 2
                },
                {
                    'system': 'ALS',
                    'status': 'Error',
                    'internal_status': 'ABEND',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSERROR1',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=6)),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 0
                }
            ]
            
            # Get filter parameter for system
            system_filter = request.GET.get('system', '')
            
            # Add system field to all jobstreams if not present (for backward compatibility)
            for js in jobstreams:
                if 'system' not in js:
                    js['system'] = 'UKBA'  # Default to UKBA if not specified
            
            # Filter by system if specified, otherwise return all
            if system_filter:
                filtered_jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            else:
                filtered_jobstreams = jobstreams
            
            # Get unique systems for filter dropdown
            unique_systems = sorted(list(set([js.get('system', 'N/A') for js in jobstreams if js.get('system')])))
            
            response = {
                'systems': unique_systems,
                'jobstreams': filtered_jobstreams,
                'total_count': len(filtered_jobstreams),
                'filtered_system': system_filter if system_filter else 'All Systems',
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def analysis(request):
    """System Analysis page view"""
    context = {
        'page_title': 'System Analysis',
    }
    return render(request, 'dashboard/analysis.html', context)


@csrf_exempt
def analysis_api(request):
    """API endpoint for system analysis - calculates statistics from jobstreams"""
    if request.method == 'GET':
        try:
            # Get all jobstreams data from the same source as homepage
            # Reuse the ukba_jobstreams_api function to ensure consistency
            system_filter = request.GET.get('system', '')
            
            # Get jobstreams data from ukba_jobstreams_api (same data source as homepage)
            # Create a mock request to call ukba_jobstreams_api internally
            from django.test import RequestFactory
            factory = RequestFactory()
            mock_request = factory.get('/api/ukba-jobstreams/', {'system': ''})
            jobstreams_response = ukba_jobstreams_api(mock_request)
            
            # Parse the JSON response
            import json
            jobstreams_data = json.loads(jobstreams_response.content)
            jobstreams = jobstreams_data.get('jobstreams', [])
            
            # Filter by system if specified
            if system_filter:
                jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            
            # Calculate statistics by system
            system_stats = {}
            
            for js in jobstreams:
                system = js.get('system', 'Unknown')
                if system not in system_stats:
                    system_stats[system] = {
                        'waiting': 0,
                        'successful': 0,
                        'failed': 0,
                        'hold': 0,
                        'total': 0
                    }
                
                system_stats[system]['total'] += 1
                
                # Count by status
                status = js.get('status', '').lower()
                if status == 'waiting':
                    system_stats[system]['waiting'] += 1
                elif status == 'successful':
                    system_stats[system]['successful'] += 1
                elif status == 'error':
                    system_stats[system]['failed'] += 1
                
                # Count by internal status
                internal_status = js.get('internal_status', '').upper()
                if internal_status == 'HOLD':
                    system_stats[system]['hold'] += 1
            
            # Format response for charts
            systems = list(system_stats.keys())
            response = {
                'systems': systems,
                'statistics': system_stats,
                'chart_data': {
                    'labels': systems,
                    'waiting': [system_stats[s]['waiting'] for s in systems],
                    'successful': [system_stats[s]['successful'] for s in systems],
                    'failed': [system_stats[s]['failed'] for s in systems],
                    'hold': [system_stats[s]['hold'] for s in systems],
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def chatbot_api(request):
    """API endpoint for chatbot - ready for AI integration"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '')
            
            # Placeholder response - replace with your AI integration
            # This is where you'll integrate your AI backend
            response = {
                'response': f"I received your message: '{user_message}'. AI integration coming soon!",
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def analysis(request):
    """System Analysis page view"""
    context = {
        'page_title': 'System Analysis',
    }
    return render(request, 'dashboard/analysis.html', context)


@csrf_exempt
def analysis_api(request):
    """API endpoint for system analysis - calculates statistics from jobstreams"""
    if request.method == 'GET':
        try:
            # Get all jobstreams data from the same source as homepage
            # Reuse the ukba_jobstreams_api function to ensure consistency
            system_filter = request.GET.get('system', '')
            
            # Get jobstreams data from ukba_jobstreams_api (same data source as homepage)
            # Create a mock request to call ukba_jobstreams_api internally
            from django.test import RequestFactory
            factory = RequestFactory()
            mock_request = factory.get('/api/ukba-jobstreams/', {'system': ''})
            jobstreams_response = ukba_jobstreams_api(mock_request)
            
            # Parse the JSON response
            import json
            jobstreams_data = json.loads(jobstreams_response.content)
            jobstreams = jobstreams_data.get('jobstreams', [])
            
            # Filter by system if specified
            if system_filter:
                jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            
            # Calculate statistics by system
            system_stats = {}
            
            for js in jobstreams:
                system = js.get('system', 'Unknown')
                if system not in system_stats:
                    system_stats[system] = {
                        'waiting': 0,
                        'successful': 0,
                        'failed': 0,
                        'hold': 0,
                        'total': 0
                    }
                
                system_stats[system]['total'] += 1
                
                # Count by status
                status = js.get('status', '').lower()
                if status == 'waiting':
                    system_stats[system]['waiting'] += 1
                elif status == 'successful':
                    system_stats[system]['successful'] += 1
                elif status == 'error':
                    system_stats[system]['failed'] += 1
                
                # Count by internal status
                internal_status = js.get('internal_status', '').upper()
                if internal_status == 'HOLD':
                    system_stats[system]['hold'] += 1
            
            # Format response for charts
            systems = list(system_stats.keys())
            response = {
                'systems': systems,
                'statistics': system_stats,
                'chart_data': {
                    'labels': systems,
                    'waiting': [system_stats[s]['waiting'] for s in systems],
                    'successful': [system_stats[s]['successful'] for s in systems],
                    'failed': [system_stats[s]['failed'] for s in systems],
                    'hold': [system_stats[s]['hold'] for s in systems],
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def architecture(request):
    """Architecture diagram and summary page view"""
    # Get diagram URL from backend - replace with your actual diagram path/URL
    # This can be from a database, settings file, or file system
    # Example paths:
    # - Static file: '/static/architecture_diagram.png'
    # - Media file: '/media/architecture_diagram.png'
    # - External URL: 'https://example.com/diagram.png'
    diagram_url = '/static/architecture_diagram.png'  # Update this path to your actual diagram location
    
    # Summary will be loaded via API (architecture_summary_api endpoint)
    # This allows AI to generate/update it dynamically
    context = {
        'page_title': 'System Architecture',
        'diagram_url': diagram_url,
    }
    return render(request, 'dashboard/architecture.html', context)


@csrf_exempt
def architecture_summary_api(request):
    """API endpoint for generating/updating architecture summary via AI"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            # This is where you'll integrate your AI code
            # The AI should analyze the architecture diagram and generate a summary
            diagram_path = data.get('diagram_path', '')
            ai_prompt = data.get('prompt', 'Generate a detailed architecture summary based on the diagram')
            
            # TODO: Integrate your AI code here
            # Example structure:
            # summary = your_ai_function(diagram_path, ai_prompt)
            
            # Placeholder response - replace with your AI integration
            response = {
                'summary': f"AI-generated summary for diagram at: {diagram_path}\n\nThis is a placeholder. Integrate your AI code to generate the actual summary.",
                'timestamp': datetime.now().isoformat(),
                'status': 'success'
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e), 'status': 'error'}, status=400)
    
    elif request.method == 'GET':
        # Return current summary
        try:
            # In production, fetch from database or cache
            response = {
                'summary': 'Architecture summary will be generated by AI...',
                'timestamp': datetime.now().isoformat()
            }
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def analysis(request):
    """System Analysis page view"""
    context = {
        'page_title': 'System Analysis',
    }
    return render(request, 'dashboard/analysis.html', context)


@csrf_exempt
def analysis_api(request):
    """API endpoint for system analysis - calculates statistics from jobstreams"""
    if request.method == 'GET':
        try:
            # Get all jobstreams data from the same source as homepage
            # Reuse the ukba_jobstreams_api function to ensure consistency
            system_filter = request.GET.get('system', '')
            
            # Get jobstreams data from ukba_jobstreams_api (same data source as homepage)
            # Create a mock request to call ukba_jobstreams_api internally
            from django.test import RequestFactory
            factory = RequestFactory()
            mock_request = factory.get('/api/ukba-jobstreams/', {'system': ''})
            jobstreams_response = ukba_jobstreams_api(mock_request)
            
            # Parse the JSON response
            import json
            jobstreams_data = json.loads(jobstreams_response.content)
            jobstreams = jobstreams_data.get('jobstreams', [])
            
            # Filter by system if specified
            if system_filter:
                jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            
            # Calculate statistics by system
            system_stats = {}
            
            for js in jobstreams:
                system = js.get('system', 'Unknown')
                if system not in system_stats:
                    system_stats[system] = {
                        'waiting': 0,
                        'successful': 0,
                        'failed': 0,
                        'hold': 0,
                        'total': 0
                    }
                
                system_stats[system]['total'] += 1
                
                # Count by status
                status = js.get('status', '').lower()
                if status == 'waiting':
                    system_stats[system]['waiting'] += 1
                elif status == 'successful':
                    system_stats[system]['successful'] += 1
                elif status == 'error':
                    system_stats[system]['failed'] += 1
                
                # Count by internal status
                internal_status = js.get('internal_status', '').upper()
                if internal_status == 'HOLD':
                    system_stats[system]['hold'] += 1
            
            # Format response for charts
            systems = list(system_stats.keys())
            response = {
                'systems': systems,
                'statistics': system_stats,
                'chart_data': {
                    'labels': systems,
                    'waiting': [system_stats[s]['waiting'] for s in systems],
                    'successful': [system_stats[s]['successful'] for s in systems],
                    'failed': [system_stats[s]['failed'] for s in systems],
                    'hold': [system_stats[s]['hold'] for s in systems],
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def monthly_run(request):
    """Monthly Run page view"""
    context = {
        'page_title': 'Monthly Run',
    }
    return render(request, 'dashboard/monthly_run.html', context)


@csrf_exempt
def monthly_run_api(request):
    """API endpoint for monthly run data with pagination"""
    if request.method == 'GET':
        try:
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            
            # Sample monthly run data - replace with your actual data source
            all_data = [
                {
                    'id': i,
                    'run_date': (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d'),
                    'run_name': f'Monthly Run {i}',
                    'status': random.choice(['Completed', 'Running', 'Failed', 'Pending']),
                    'records_processed': random.randint(1000, 50000),
                    'duration': f"{random.randint(5, 120)} minutes",
                    'initiated_by': random.choice(['System', 'Admin', 'User']),
                }
                for i in range(1, 101)  # 100 sample records
            ]
            
            # Pagination
            total_records = len(all_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = all_data[start_index:end_index]
            
            response = {
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                }
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def analysis(request):
    """System Analysis page view"""
    context = {
        'page_title': 'System Analysis',
    }
    return render(request, 'dashboard/analysis.html', context)


@csrf_exempt
def analysis_api(request):
    """API endpoint for system analysis - calculates statistics from jobstreams"""
    if request.method == 'GET':
        try:
            # Get all jobstreams data from the same source as homepage
            # Reuse the ukba_jobstreams_api function to ensure consistency
            system_filter = request.GET.get('system', '')
            
            # Get jobstreams data from ukba_jobstreams_api (same data source as homepage)
            # Create a mock request to call ukba_jobstreams_api internally
            from django.test import RequestFactory
            factory = RequestFactory()
            mock_request = factory.get('/api/ukba-jobstreams/', {'system': ''})
            jobstreams_response = ukba_jobstreams_api(mock_request)
            
            # Parse the JSON response
            import json
            jobstreams_data = json.loads(jobstreams_response.content)
            jobstreams = jobstreams_data.get('jobstreams', [])
            
            # Filter by system if specified
            if system_filter:
                jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            
            # Calculate statistics by system
            system_stats = {}
            
            for js in jobstreams:
                system = js.get('system', 'Unknown')
                if system not in system_stats:
                    system_stats[system] = {
                        'waiting': 0,
                        'successful': 0,
                        'failed': 0,
                        'hold': 0,
                        'total': 0
                    }
                
                system_stats[system]['total'] += 1
                
                # Count by status
                status = js.get('status', '').lower()
                if status == 'waiting':
                    system_stats[system]['waiting'] += 1
                elif status == 'successful':
                    system_stats[system]['successful'] += 1
                elif status == 'error':
                    system_stats[system]['failed'] += 1
                
                # Count by internal status
                internal_status = js.get('internal_status', '').upper()
                if internal_status == 'HOLD':
                    system_stats[system]['hold'] += 1
            
            # Format response for charts
            systems = list(system_stats.keys())
            response = {
                'systems': systems,
                'statistics': system_stats,
                'chart_data': {
                    'labels': systems,
                    'waiting': [system_stats[s]['waiting'] for s in systems],
                    'successful': [system_stats[s]['successful'] for s in systems],
                    'failed': [system_stats[s]['failed'] for s in systems],
                    'hold': [system_stats[s]['hold'] for s in systems],
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def code_push_status_api(request):
    """API endpoint for code push status - can be updated from external code"""
    if request.method == 'GET':
        # Return current status
        status_list = list(CODE_PUSH_STATUS.values())
        return JsonResponse({
            'code_push_status': status_list,
            'timestamp': datetime.now().isoformat()
        })
    
    elif request.method == 'POST':
        # Update status from external code
        try:
            data = json.loads(request.body)
            repository = data.get('repository')
            last_push_time = data.get('last_push_time')
            status = data.get('status', 'success')
            
            if repository in CODE_PUSH_STATUS:
                CODE_PUSH_STATUS[repository]['last_push_time'] = last_push_time
                CODE_PUSH_STATUS[repository]['status'] = status
                CODE_PUSH_STATUS[repository]['updated_at'] = datetime.now().isoformat()
                
                return JsonResponse({
                    'message': f'Status updated for {repository}',
                    'status': 'success'
                })
            else:
                return JsonResponse({
                    'error': f'Repository {repository} not found',
                    'status': 'error'
                }, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e), 'status': 'error'}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def analysis(request):
    """System Analysis page view"""
    context = {
        'page_title': 'System Analysis',
    }
    return render(request, 'dashboard/analysis.html', context)


@csrf_exempt
def analysis_api(request):
    """API endpoint for system analysis - calculates statistics from jobstreams"""
    if request.method == 'GET':
        try:
            # Get all jobstreams data from the same source as homepage
            # Reuse the ukba_jobstreams_api function to ensure consistency
            system_filter = request.GET.get('system', '')
            
            # Get jobstreams data from ukba_jobstreams_api (same data source as homepage)
            # Create a mock request to call ukba_jobstreams_api internally
            from django.test import RequestFactory
            factory = RequestFactory()
            mock_request = factory.get('/api/ukba-jobstreams/', {'system': ''})
            jobstreams_response = ukba_jobstreams_api(mock_request)
            
            # Parse the JSON response
            import json
            jobstreams_data = json.loads(jobstreams_response.content)
            jobstreams = jobstreams_data.get('jobstreams', [])
            
            # Filter by system if specified
            if system_filter:
                jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            
            # Calculate statistics by system
            system_stats = {}
            
            for js in jobstreams:
                system = js.get('system', 'Unknown')
                if system not in system_stats:
                    system_stats[system] = {
                        'waiting': 0,
                        'successful': 0,
                        'failed': 0,
                        'hold': 0,
                        'total': 0
                    }
                
                system_stats[system]['total'] += 1
                
                # Count by status
                status = js.get('status', '').lower()
                if status == 'waiting':
                    system_stats[system]['waiting'] += 1
                elif status == 'successful':
                    system_stats[system]['successful'] += 1
                elif status == 'error':
                    system_stats[system]['failed'] += 1
                
                # Count by internal status
                internal_status = js.get('internal_status', '').upper()
                if internal_status == 'HOLD':
                    system_stats[system]['hold'] += 1
            
            # Format response for charts
            systems = list(system_stats.keys())
            response = {
                'systems': systems,
                'statistics': system_stats,
                'chart_data': {
                    'labels': systems,
                    'waiting': [system_stats[s]['waiting'] for s in systems],
                    'successful': [system_stats[s]['successful'] for s in systems],
                    'failed': [system_stats[s]['failed'] for s in systems],
                    'hold': [system_stats[s]['hold'] for s in systems],
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def sources_status_api(request):
    """API endpoint for sources status data with pagination"""
    if request.method == 'GET':
        try:
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            
            # Sample sources status data - replace with your actual data source
            source_names = ['Database A', 'Database B', 'API Source 1', 'API Source 2', 
                          'File System', 'Cloud Storage', 'External Service', 'Data Warehouse']
            
            all_data = [
                {
                    'id': i,
                    'source_name': random.choice(source_names),
                    'status': random.choice(['Received', 'Processing', 'Failed', 'Pending', 'Completed']),
                    'records_count': random.randint(100, 10000),
                    'last_update': (datetime.now() - timedelta(hours=random.randint(1, 72))).strftime('%Y-%m-%d %H:%M:%S'),
                    'file_size': f"{random.randint(1, 500)} MB",
                    'error_message': '' if random.random() > 0.2 else 'Connection timeout',
                }
                for i in range(1, 101)  # 100 sample records
            ]
            
            # Pagination
            total_records = len(all_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = all_data[start_index:end_index]
            
            response = {
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                }
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def analysis(request):
    """System Analysis page view"""
    context = {
        'page_title': 'System Analysis',
    }
    return render(request, 'dashboard/analysis.html', context)


@csrf_exempt
def analysis_api(request):
    """API endpoint for system analysis - calculates statistics from jobstreams"""
    if request.method == 'GET':
        try:
            # Get all jobstreams data from the same source as homepage
            # Reuse the ukba_jobstreams_api function to ensure consistency
            system_filter = request.GET.get('system', '')
            
            # Get jobstreams data from ukba_jobstreams_api (same data source as homepage)
            # Create a mock request to call ukba_jobstreams_api internally
            from django.test import RequestFactory
            factory = RequestFactory()
            mock_request = factory.get('/api/ukba-jobstreams/', {'system': ''})
            jobstreams_response = ukba_jobstreams_api(mock_request)
            
            # Parse the JSON response
            import json
            jobstreams_data = json.loads(jobstreams_response.content)
            jobstreams = jobstreams_data.get('jobstreams', [])
            
            # Filter by system if specified
            if system_filter:
                jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            
            # Calculate statistics by system
            system_stats = {}
            
            for js in jobstreams:
                system = js.get('system', 'Unknown')
                if system not in system_stats:
                    system_stats[system] = {
                        'waiting': 0,
                        'successful': 0,
                        'failed': 0,
                        'hold': 0,
                        'total': 0
                    }
                
                system_stats[system]['total'] += 1
                
                # Count by status
                status = js.get('status', '').lower()
                if status == 'waiting':
                    system_stats[system]['waiting'] += 1
                elif status == 'successful':
                    system_stats[system]['successful'] += 1
                elif status == 'error':
                    system_stats[system]['failed'] += 1
                
                # Count by internal status
                internal_status = js.get('internal_status', '').upper()
                if internal_status == 'HOLD':
                    system_stats[system]['hold'] += 1
            
            # Format response for charts
            systems = list(system_stats.keys())
            response = {
                'systems': systems,
                'statistics': system_stats,
                'chart_data': {
                    'labels': systems,
                    'waiting': [system_stats[s]['waiting'] for s in systems],
                    'successful': [system_stats[s]['successful'] for s in systems],
                    'failed': [system_stats[s]['failed'] for s in systems],
                    'hold': [system_stats[s]['hold'] for s in systems],
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def code_push_status_api(request):
    """API endpoint for code push status - can be updated from external code"""
    if request.method == 'GET':
        # Return current status
        status_list = list(CODE_PUSH_STATUS.values())
        return JsonResponse({
            'code_push_status': status_list,
            'timestamp': datetime.now().isoformat()
        })
    
    elif request.method == 'POST':
        # Update status from external code
        try:
            data = json.loads(request.body)
            repository = data.get('repository')
            last_push_time = data.get('last_push_time')
            status = data.get('status', 'success')
            
            if repository in CODE_PUSH_STATUS:
                CODE_PUSH_STATUS[repository]['last_push_time'] = last_push_time
                CODE_PUSH_STATUS[repository]['status'] = status
                CODE_PUSH_STATUS[repository]['updated_at'] = datetime.now().isoformat()
                
                return JsonResponse({
                    'message': f'Status updated for {repository}',
                    'status': 'success'
                })
            else:
                return JsonResponse({
                    'error': f'Repository {repository} not found',
                    'status': 'error'
                }, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e), 'status': 'error'}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def analysis(request):
    """System Analysis page view"""
    context = {
        'page_title': 'System Analysis',
    }
    return render(request, 'dashboard/analysis.html', context)


@csrf_exempt
def analysis_api(request):
    """API endpoint for system analysis - calculates statistics from jobstreams"""
    if request.method == 'GET':
        try:
            # Get all jobstreams data from the same source as homepage
            # Reuse the ukba_jobstreams_api function to ensure consistency
            system_filter = request.GET.get('system', '')
            
            # Get jobstreams data from ukba_jobstreams_api (same data source as homepage)
            # Create a mock request to call ukba_jobstreams_api internally
            from django.test import RequestFactory
            factory = RequestFactory()
            mock_request = factory.get('/api/ukba-jobstreams/', {'system': ''})
            jobstreams_response = ukba_jobstreams_api(mock_request)
            
            # Parse the JSON response
            import json
            jobstreams_data = json.loads(jobstreams_response.content)
            jobstreams = jobstreams_data.get('jobstreams', [])
            
            # Filter by system if specified
            if system_filter:
                jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            
            # Calculate statistics by system
            system_stats = {}
            
            for js in jobstreams:
                system = js.get('system', 'Unknown')
                if system not in system_stats:
                    system_stats[system] = {
                        'waiting': 0,
                        'successful': 0,
                        'failed': 0,
                        'hold': 0,
                        'total': 0
                    }
                
                system_stats[system]['total'] += 1
                
                # Count by status
                status = js.get('status', '').lower()
                if status == 'waiting':
                    system_stats[system]['waiting'] += 1
                elif status == 'successful':
                    system_stats[system]['successful'] += 1
                elif status == 'error':
                    system_stats[system]['failed'] += 1
                
                # Count by internal status
                internal_status = js.get('internal_status', '').upper()
                if internal_status == 'HOLD':
                    system_stats[system]['hold'] += 1
            
            # Format response for charts
            systems = list(system_stats.keys())
            response = {
                'systems': systems,
                'statistics': system_stats,
                'chart_data': {
                    'labels': systems,
                    'waiting': [system_stats[s]['waiting'] for s in systems],
                    'successful': [system_stats[s]['successful'] for s in systems],
                    'failed': [system_stats[s]['failed'] for s in systems],
                    'hold': [system_stats[s]['hold'] for s in systems],
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def ukba_jobstreams_api(request):
    """API endpoint for UKBA jobstreams data from TWS API"""
    if request.method == 'GET':
        try:
            # TODO: Replace this with actual TWS API call
            # Example structure for TWS API integration:
            # tws_api_url = "YOUR_TWS_API_ENDPOINT"
            # tws_headers = {
            #     "Authorization": "Bearer YOUR_TOKEN",
            #     "Content-Type": "application/json"
            # }
            # response = requests.get(tws_api_url, headers=tws_headers, params={"system": "UKBA"})
            # tws_data = response.json()
            
            # Sample data structure matching the image description
            # This will be replaced with actual TWS API response parsing
            jobstreams = [
                {
                    'status': 'Waiting',
                    'internal_status': 'HOLD',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBCMDLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': format_schedule_time(datetime.now() - timedelta(days=6)),
                    'not_satisfied_dependencies': 1,
                    'total_jobs': 1,
                    'success_jobs': 0
                },
                {
                    'status': 'Waiting',
                    'internal_status': 'HOLD',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBCMDD',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=5)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 1,
                    'total_jobs': 2,
                    'success_jobs': 0
                },
                {
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBDAILY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=4)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 1
                },
                {
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBDLYDT',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=3)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 3,
                    'success_jobs': 3
                },
                {
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBOTM',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=2)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 2,
                    'success_jobs': 2
                },
                {
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBWEEKLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=1)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 1
                },
                {
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBMONTHLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': datetime.now().strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 1
                },
                {
                    'status': 'Error',
                    'internal_status': 'ABEND',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBERROR1',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=7)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 2,
                    'success_jobs': 0
                },
                {
                    'status': 'Error',
                    'internal_status': 'ABEND',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWUKBERROR2',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=8)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 0
                },
                # ALS System jobstreams
                {
                    'system': 'ALS',
                    'status': 'Waiting',
                    'internal_status': 'HOLD',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSCMDLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=5)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 1,
                    'total_jobs': 1,
                    'success_jobs': 0
                },
                {
                    'system': 'ALS',
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSDAILY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=4)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 2,
                    'success_jobs': 2
                },
                {
                    'system': 'ALS',
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSDLYDT',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=3)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 1
                },
                {
                    'system': 'ALS',
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSOTM',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=2)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 3,
                    'success_jobs': 3
                },
                {
                    'system': 'ALS',
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSWEEKLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=1)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 1
                },
                {
                    'system': 'ALS',
                    'status': 'Successful',
                    'internal_status': 'SUCC',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSMONTHLY',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': datetime.now().strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 2,
                    'success_jobs': 2
                },
                {
                    'system': 'ALS',
                    'status': 'Error',
                    'internal_status': 'ABEND',
                    'folder': '/',
                    'job_stream': 'CCRAPSCWALSERROR1',
                    'workstation': '/CCR-AWS-PROD',
                    'scheduled_time': (datetime.now() - timedelta(days=6)).strftime('%m/%d/%y %I:%M %p GMT'),
                    'not_satisfied_dependencies': 0,
                    'total_jobs': 1,
                    'success_jobs': 0
                }
            ]
            
            # Get filter parameter for system
            system_filter = request.GET.get('system', '')
            
            # Add system field to all jobstreams if not present (for backward compatibility)
            for js in jobstreams:
                if 'system' not in js:
                    js['system'] = 'UKBA'  # Default to UKBA if not specified
            
            # Filter by system if specified, otherwise return all
            if system_filter:
                filtered_jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            else:
                filtered_jobstreams = jobstreams
            
            # Get unique systems for filter dropdown
            unique_systems = sorted(list(set([js.get('system', 'N/A') for js in jobstreams if js.get('system')])))
            
            response = {
                'systems': unique_systems,
                'jobstreams': filtered_jobstreams,
                'total_count': len(filtered_jobstreams),
                'filtered_system': system_filter if system_filter else 'All Systems',
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def analysis(request):
    """System Analysis page view"""
    context = {
        'page_title': 'System Analysis',
    }
    return render(request, 'dashboard/analysis.html', context)


@csrf_exempt
def analysis_api(request):
    """API endpoint for system analysis - calculates statistics from jobstreams"""
    if request.method == 'GET':
        try:
            # Get all jobstreams data from the same source as homepage
            # Reuse the ukba_jobstreams_api function to ensure consistency
            system_filter = request.GET.get('system', '')
            
            # Get jobstreams data from ukba_jobstreams_api (same data source as homepage)
            # Create a mock request to call ukba_jobstreams_api internally
            from django.test import RequestFactory
            factory = RequestFactory()
            mock_request = factory.get('/api/ukba-jobstreams/', {'system': ''})
            jobstreams_response = ukba_jobstreams_api(mock_request)
            
            # Parse the JSON response
            import json
            jobstreams_data = json.loads(jobstreams_response.content)
            jobstreams = jobstreams_data.get('jobstreams', [])
            
            # Filter by system if specified
            if system_filter:
                jobstreams = [js for js in jobstreams if js.get('system', '').upper() == system_filter.upper()]
            
            # Calculate statistics by system
            system_stats = {}
            
            for js in jobstreams:
                system = js.get('system', 'Unknown')
                if system not in system_stats:
                    system_stats[system] = {
                        'waiting': 0,
                        'successful': 0,
                        'failed': 0,
                        'hold': 0,
                        'total': 0
                    }
                
                system_stats[system]['total'] += 1
                
                # Count by status
                status = js.get('status', '').lower()
                if status == 'waiting':
                    system_stats[system]['waiting'] += 1
                elif status == 'successful':
                    system_stats[system]['successful'] += 1
                elif status == 'error':
                    system_stats[system]['failed'] += 1
                
                # Count by internal status
                internal_status = js.get('internal_status', '').upper()
                if internal_status == 'HOLD':
                    system_stats[system]['hold'] += 1
            
            # Format response for charts
            systems = list(system_stats.keys())
            response = {
                'systems': systems,
                'statistics': system_stats,
                'chart_data': {
                    'labels': systems,
                    'waiting': [system_stats[s]['waiting'] for s in systems],
                    'successful': [system_stats[s]['successful'] for s in systems],
                    'failed': [system_stats[s]['failed'] for s in systems],
                    'hold': [system_stats[s]['hold'] for s in systems],
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def daily_run(request):
    """Daily Run Status page view"""
    context = {
        'page_title': 'Daily Run Status',
    }
    return render(request, 'dashboard/daily_run.html', context)


@csrf_exempt
def daily_run_api(request):
    """API endpoint for daily run status - reads from CSV file in backend"""
    if request.method == 'GET':
        try:
            # Get the base directory from settings
            BASE_DIR = settings.BASE_DIR
            
            # Path to CSV file - you can change this to your actual CSV file location
            csv_file_path = BASE_DIR / 'data' / 'daily_run_status.csv'
            
            # Create data directory if it doesn't exist
            csv_file_path.parent.mkdir(exist_ok=True)
            
            # If CSV file doesn't exist, create a sample one
            if not csv_file_path.exists():
                # Create sample CSV data
                sample_data = [
                    ['Date', 'Run_ID', 'System', 'Status', 'Start_Time', 'End_Time', 'Duration', 'Records_Processed', 'Success_Rate', 'Error_Message'],
                    [datetime.now().strftime('%Y-%m-%d'), 'RUN001', 'UKBA', 'Completed', '06:00:00', '06:45:00', '45 min', '12500', '100%', ''],
                    [(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), 'RUN002', 'UKBA', 'Completed', '06:00:00', '06:50:00', '50 min', '13200', '100%', ''],
                    [(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), 'RUN003', 'UKBA', 'Failed', '06:00:00', '06:15:00', '15 min', '8500', '65%', 'Database connection timeout'],
                    [(datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), 'RUN004', 'SYSTEM2', 'Completed', '07:00:00', '07:30:00', '30 min', '9800', '100%', ''],
                    [(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'), 'RUN005', 'SYSTEM2', 'Running', '07:00:00', '', '', '5500', '85%', ''],
                    [(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'), 'RUN006', 'SYSTEM3', 'Completed', '08:00:00', '08:20:00', '20 min', '7200', '100%', ''],
                    [(datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'), 'RUN007', 'UKBA', 'Completed', '06:00:00', '06:55:00', '55 min', '14100', '100%', ''],
                    [(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'), 'RUN008', 'SYSTEM2', 'Failed', '07:00:00', '07:10:00', '10 min', '3200', '40%', 'File not found'],
                ]
                
                with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(sample_data)
            
            # Read CSV file
            csv_data = []
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    csv_data.append(dict(row))
            
            # Get pagination parameters
            page = int(request.GET.get('page', 1))
            per_page = int(request.GET.get('per_page', 10))
            search = request.GET.get('search', '').lower()
            
            # Apply search filter
            if search:
                filtered_data = [
                    row for row in csv_data 
                    if any(search in str(value).lower() for value in row.values())
                ]
            else:
                filtered_data = csv_data
            
            # Pagination
            total_records = len(filtered_data)
            start_index = (page - 1) * per_page
            end_index = start_index + per_page
            paginated_data = filtered_data[start_index:end_index]
            
            # Get headers from first row if available
            headers = list(csv_data[0].keys()) if csv_data else []
            
            response = {
                'headers': headers,
                'data': paginated_data,
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_records': total_records,
                    'total_pages': (total_records + per_page - 1) // per_page if total_records > 0 else 0,
                    'has_next': end_index < total_records,
                    'has_prev': page > 1,
                },
                'timestamp': datetime.now().isoformat()
            }
            
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)
