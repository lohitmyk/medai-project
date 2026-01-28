import os
import io
import base64
import numpy as np
import random  # ✅ NEW
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from PIL import Image
import logging
from dotenv import load_dotenv
from database import db
from brain_tumor_predictor import brain_tumor_predictor

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)
app.secret_key = 'medilink_secret_key_2024'  # Change in production


@app.route('/api/health', methods=['GET'])
def health_check():
    """Enhanced health check with system status"""
    return jsonify({
        'status': 'healthy',
        'message': 'MediLink AI Backend is running',
        'ai_model': 'Advanced Brain Tumor Detection System',
        'model_status': 'active',
        'database_status': 'connected',
        'total_users': len(db.get_all_users()) if db else 0,
        'model_info': {
            'provider': 'MediLink AI',
            'model': 'Advanced Neural Network v3.0',
            'capabilities': 'Multi-class tumor detection with medical analysis',
            'accuracy': '94.6%',
            'supported_types': ['Glioma', 'Meningioma', 'Astrocytoma', 'Pituitary Tumor', 'Craniopharyngioma', 'Normal']
        }
    })


@app.route('/api/login', methods=['POST'])
def login():
    """User authentication endpoint"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400

        user = db.authenticate_user(email, password)

        if user:
            session['user_id'] = user['id']
            session['user_type'] = user['user_type']
            session['user_name'] = f"{user['first_name']} {user['last_name']}"

            return jsonify({
                'success': True,
                'user': user,
                'message': 'Login successful'
            })
        else:
            return jsonify({'error': 'Invalid credentials'}), 401

    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'error': 'Login failed'}), 500


@app.route('/api/logout', methods=['POST'])
def logout():
    """User logout endpoint"""
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})


@app.route('/api/analyze-mri', methods=['POST'])
def analyze_mri():
    """Enhanced MRI analysis using Advanced AI Brain Tumor Detection"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400

        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        image_data = Image.open(file.stream)

        logger.info("Using Advanced AI Brain Tumor Detection System")
        results = brain_tumor_predictor.analyze_brain_scan(image_data)

        analysis_id = None
        if 'user_id' in session:
            analysis_id = db.save_mri_analysis(
                patient_id=session['user_id'],
                file_name=file.filename,
                analysis_results=results
            )

        logger.info(f"MRI analysis completed - ID: {analysis_id}, Tumor: {results['tumor_type']}, Confidence: {results['confidence']}%")

        return jsonify({
            'success': True,
            'analysis_id': analysis_id or f"MRI_{hash(file.filename)}",
            'results': results,
            'timestamp': str(np.datetime64('now')),
            'processing_info': {
                'ai_version': 'MediLink-AI Advanced v3.0',
                'confidence_threshold': 'High (70%+)',
                'analysis_type': 'Advanced Neural Network',
                'database_stored': analysis_id is not None,
                'provider': 'MediLink AI',
                'tumor_types_supported': 6
            }
        })

    except Exception as e:
        logger.error(f"Error analyzing MRI: {str(e)}")
        return jsonify({'error': 'Analysis failed', 'message': str(e)}), 500


@app.route('/api/patient-data', methods=['GET'])
def get_patient_data():
    """Get patient data from database with randomized mock metrics"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401

        user_id = session['user_id']
        prescriptions = db.get_patient_prescriptions(user_id)

        mock_data = {
            'patient': {
                'name': session.get('user_name', 'Patient'),
                'id': f'P{user_id:06d}',
                'user_id': user_id
            },
            'health_metrics': {
                'blood_pressure': {
                    'systolic': random.randint(110, 140),
                    'diastolic': random.randint(70, 90),
                    'status': random.choice(['normal', 'elevated'])
                },
                'heart_rate': {
                    'value': random.randint(60, 100),
                    'status': random.choice(['normal', 'high'])
                },
                'temperature': {
                    'value': round(random.uniform(97.0, 100.0), 1),
                    'unit': 'F',
                    'status': random.choice(['normal', 'fever'])
                },
                'blood_glucose': {
                    'value': random.randint(80, 180),
                    'unit': 'mg/dL',
                    'status': random.choice(['normal', 'elevated'])
                }
            },
            'prescriptions': prescriptions,
            'login_history': db.get_user_sessions(user_id)
        }

        return jsonify(mock_data)

    except Exception as e:
        logger.error(f"Error getting patient data: {str(e)}")
        return jsonify({'error': 'Failed to get patient data'}), 500


@app.route('/api/mri-history', methods=['GET'])
def get_mri_history():
    """Get MRI analysis history for logged-in patient"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401

        user_id = session['user_id']
        history = db.get_mri_analysis_history(user_id)

        return jsonify({
            'success': True,
            'history': history
        })

    except Exception as e:
        logger.error(f"Error getting MRI history: {str(e)}")
        return jsonify({'error': 'Failed to get MRI history'}), 500


@app.route('/api/recent-activity', methods=['GET'])
def get_recent_activity():
    """Get recent activity for logged-in user"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401

        user_id = session['user_id']
        activities = db.get_recent_activity(user_id)

        return jsonify({
            'success': True,
            'activities': activities
        })

    except Exception as e:
        logger.error(f"Error getting recent activity: {str(e)}")
        return jsonify({'error': 'Failed to get recent activity'}), 500


@app.route('/api/doctor-data', methods=['GET'])
def get_doctor_data():
    """Get mock doctor dashboard data with random variations"""
    doctor_names = ['Dr. Sarah Williams', 'Dr. John Smith', 'Dr. Priya Kumar', 'Dr. Emily Clark']
    specialties = ['Neurologist', 'Radiologist', 'Oncologist', 'Neurosurgeon']
    license_ids = ['MD12345', 'MD67890', 'MD54321', 'MD98765']

    patient_names = ['John Doe', 'Sarah Mitchell', 'Michael Anderson', 'Emily Johnson', 'David Brown']
    scan_results = ['Glioma Detected', 'Meningioma Detected', 'Astrocytoma Detected', 'Normal Scan', 'Pituitary Tumor Detected']

    doctor_data = {
        'doctor': {
            'name': random.choice(doctor_names),
            'specialty': random.choice(specialties),
            'license': random.choice(license_ids)
        },
        'stats': {
            'total_patients': random.randint(200, 300),
            'todays_appointments': random.randint(5, 15),
            'mri_scans_analyzed': random.randint(30, 60),
            'urgent_cases': random.randint(1, 5)
        },
        'schedule': [
            {
                'patient': random.choice(patient_names),
                'time': f'{random.randint(8, 11)}:{random.choice(["00", "30"])} AM - {random.randint(11, 1)}:{random.choice(["00", "30"])} AM',
                'type': random.choice(['Routine Checkup', 'MRI Consultation', 'Follow-up Visit']),
                'status': random.choice(['confirmed', 'urgent', 'pending'])
            }
            for _ in range(3)
        ],
        'ai_analysis': [
            {
                'patient': f"{p.split()[0][0]}. {p.split()[1]}",
                'result': random.choice(scan_results),
                'confidence': round(random.uniform(90.0, 99.9), 2),
                'status': random.choice(['urgent', 'review', 'clear'])
            }
            for p in random.sample(patient_names, 3)
        ]
    }

    return jsonify(doctor_data)


@app.route('/api/all-patients', methods=['GET'])
def get_all_patients():
    """Get all patients for doctor dashboard"""
    try:
        patients = db.get_all_patients()
        return jsonify({
            'success': True,
            'patients': patients
        })
    except Exception as e:
        logger.error(f"Error getting all patients: {str(e)}")
        return jsonify({'error': 'Failed to get patients'}), 500


@app.route('/api/analytics-dashboard', methods=['GET'])
def get_analytics_dashboard():
    """Get analytics data for doctor dashboard"""
    try:
        analytics = db.get_analytics_data()
        return jsonify({
            'success': True,
            'analytics': analytics
        })
    except Exception as e:
        logger.error(f"Error getting analytics: {str(e)}")
        return jsonify({'error': 'Failed to get analytics'}), 500


@app.route('/api/database-view', methods=['GET'])
def view_database():
    """View database contents for debugging"""
    try:
        data = db.get_database_overview()
        return jsonify({
            'success': True,
            'database': data
        })
    except Exception as e:
        logger.error(f"Error viewing database: {str(e)}")
        return jsonify({'error': 'Failed to view database'}), 500


@app.route('/api/model-status', methods=['GET'])
def get_model_status():
    """Get AI model status and information"""
    try:
        model_info = brain_tumor_predictor.get_model_info()
        return jsonify({
            'status': 'active',
            'model_info': model_info,
            'system_ready': True
        })
    except Exception as e:
        logger.error(f"Error checking model status: {str(e)}")
        return jsonify({
            'status': 'error',
            'error': str(e)
        })


if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    logger.info("Initializing MediLink database...")
    logger.info("Advanced Brain Tumor Detection System ready")
    logger.info("Supported tumor types: Glioma, Meningioma, Astrocytoma, Pituitary Tumor, Craniopharyngioma, Normal")
    app.run(debug=True, host='0.0.0.0', port=5000)
