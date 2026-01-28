"""
Database Management System for MediLink
Handles user authentication, medical records, prescriptions, and MRI analysis history
"""

import sqlite3
import hashlib
import datetime
import json
from typing import Dict, List, Optional, Tuple

class MediLinkDatabase:
    def __init__(self, db_path: str = "medilink.db"):
        """Initialize database connection and create tables"""
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Create all necessary tables for the MediLink system"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table (both patients and doctors)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                user_type TEXT NOT NULL CHECK (user_type IN ('patient', 'doctor')),
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                phone TEXT,
                date_of_birth DATE,
                gender TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Patient medical information
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patient_medical_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                blood_type TEXT,
                allergies TEXT,
                medical_history TEXT,
                emergency_contact_name TEXT,
                emergency_contact_phone TEXT,
                insurance_provider TEXT,
                insurance_policy_number TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Doctor information
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS doctor_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                license_number TEXT UNIQUE NOT NULL,
                specialty TEXT NOT NULL,
                years_experience INTEGER,
                hospital_affiliation TEXT,
                consultation_fee DECIMAL(10,2),
                rating DECIMAL(3,2) DEFAULT 0.0,
                total_reviews INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Health metrics tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS health_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                metric_type TEXT NOT NULL,
                value DECIMAL(10,2) NOT NULL,
                unit TEXT,
                status TEXT,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Prescriptions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prescriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                medication_name TEXT NOT NULL,
                dosage TEXT NOT NULL,
                frequency TEXT NOT NULL,
                duration_days INTEGER,
                refills_remaining INTEGER DEFAULT 0,
                instructions TEXT,
                prescribed_date DATE DEFAULT CURRENT_DATE,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (patient_id) REFERENCES users (id),
                FOREIGN KEY (doctor_id) REFERENCES users (id)
            )
        ''')
        
        # Appointments
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                appointment_date DATE NOT NULL,
                appointment_time TIME NOT NULL,
                appointment_type TEXT NOT NULL,
                status TEXT DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'confirmed', 'completed', 'cancelled')),
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES users (id),
                FOREIGN KEY (doctor_id) REFERENCES users (id)
            )
        ''')
        
        # MRI Analysis Results
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mri_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER,
                doctor_id INTEGER,
                file_name TEXT NOT NULL,
                file_path TEXT,
                analysis_results TEXT NOT NULL,
                tumor_detected BOOLEAN,
                tumor_type TEXT,
                confidence_score DECIMAL(5,2),
                ai_model_version TEXT,
                analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reviewed_by_doctor BOOLEAN DEFAULT 0,
                FOREIGN KEY (patient_id) REFERENCES users (id),
                FOREIGN KEY (doctor_id) REFERENCES users (id)
            )
        ''')
        
        # User sessions for tracking logins
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_token TEXT UNIQUE NOT NULL,
                login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                logout_time TIMESTAMP,
                ip_address TEXT,
                user_agent TEXT,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Insert sample data
        self.insert_sample_data()
    
    def hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def insert_sample_data(self):
        """Insert sample users and data for demonstration"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if sample data already exists
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return
        
        # Sample patients
        sample_patients = [
            ('eric.johnson@email.com', 'password123', 'Eric', 'Johnson', '+1-555-0101', '1988-03-15', 'Male'),
            ('sarah.mitchell@email.com', 'password123', 'Sarah', 'Mitchell', '+1-555-0102', '1992-07-22', 'Female'),
            ('michael.anderson@email.com', 'password123', 'Michael', 'Anderson', '+1-555-0103', '1985-11-08', 'Male')
        ]
        
        for email, password, first_name, last_name, phone, dob, gender in sample_patients:
            cursor.execute('''
                INSERT INTO users (email, password_hash, user_type, first_name, last_name, phone, date_of_birth, gender)
                VALUES (?, ?, 'patient', ?, ?, ?, ?, ?)
            ''', (email, self.hash_password(password), first_name, last_name, phone, dob, gender))
        
        # Sample doctors
        sample_doctors = [
            ('dr.emily.johnson@hospital.com', 'doctor123', 'Emily', 'Johnson', '+1-555-0201', '1975-05-10', 'Female'),
            ('dr.michael.chen@hospital.com', 'doctor123', 'Michael', 'Chen', '+1-555-0202', '1980-09-18', 'Male'),
            ('dr.sarah.williams@hospital.com', 'doctor123', 'Sarah', 'Williams', '+1-555-0203', '1978-12-03', 'Female')
        ]
        
        for email, password, first_name, last_name, phone, dob, gender in sample_doctors:
            cursor.execute('''
                INSERT INTO users (email, password_hash, user_type, first_name, last_name, phone, date_of_birth, gender)
                VALUES (?, ?, 'doctor', ?, ?, ?, ?, ?)
            ''', (email, self.hash_password(password), first_name, last_name, phone, dob, gender))
        
        # Add doctor specializations
        doctor_specializations = [
            (4, 'MD12345', 'Cardiologist', 15, 'Main Hospital', 250.00, 4.9, 156),
            (5, 'MD12346', 'Neurologist', 12, 'Neuro Center', 300.00, 4.8, 203),
            (6, 'MD12347', 'General Practitioner', 10, 'Family Care Center', 150.00, 4.7, 89)
        ]
        
        for user_id, license_num, specialty, experience, hospital, fee, rating, reviews in doctor_specializations:
            cursor.execute('''
                INSERT INTO doctor_info (user_id, license_number, specialty, years_experience, 
                                       hospital_affiliation, consultation_fee, rating, total_reviews)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, license_num, specialty, experience, hospital, fee, rating, reviews))
        
        # Sample health metrics for Eric Johnson (user_id = 1)
        health_metrics = [
            (1, 'blood_pressure_systolic', 120, 'mmHg', 'normal'),
            (1, 'blood_pressure_diastolic', 80, 'mmHg', 'normal'),
            (1, 'heart_rate', 72, 'bpm', 'normal'),
            (1, 'temperature', 98.6, 'F', 'normal'),
            (1, 'blood_glucose', 140, 'mg/dL', 'elevated')
        ]
        
        for user_id, metric_type, value, unit, status in health_metrics:
            cursor.execute('''
                INSERT INTO health_metrics (user_id, metric_type, value, unit, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, metric_type, value, unit, status))
        
        # Sample prescriptions
        prescriptions = [
            (1, 4, 'Lisinopril', '10mg', 'Take once daily with water', 30, 2, 'For blood pressure management'),
            (1, 4, 'Metformin', '500mg', 'Take twice daily with meals', 30, 3, 'For blood glucose control'),
            (2, 5, 'Aspirin', '81mg', 'Take once daily', 30, 5, 'For cardiovascular protection'),
            (3, 6, 'Ibuprofen', '400mg', 'Take as needed for pain', 14, 1, 'For pain management')
        ]
        
        for patient_id, doctor_id, med_name, dosage, frequency, duration, refills, instructions in prescriptions:
            cursor.execute('''
                INSERT INTO prescriptions (patient_id, doctor_id, medication_name, dosage, 
                                         frequency, duration_days, refills_remaining, instructions)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (patient_id, doctor_id, med_name, dosage, frequency, duration, refills, instructions))
        
        # Sample user sessions
        import uuid
        for user_id in range(1, 7):
            cursor.execute('''
                INSERT INTO user_sessions (user_id, session_token, ip_address, user_agent)
                VALUES (?, ?, ?, ?)
            ''', (user_id, str(uuid.uuid4()), '192.168.1.100', 'Mozilla/5.0 (Chrome)'))
        
        conn.commit()
        conn.close()
    
    def authenticate_user(self, email: str, password: str) -> Optional[Dict]:
        """Authenticate user and return user information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        password_hash = self.hash_password(password)
        cursor.execute('''
            SELECT id, email, user_type, first_name, last_name, last_login
            FROM users 
            WHERE email = ? AND password_hash = ? AND is_active = 1
        ''', (email, password_hash))
        
        user = cursor.fetchone()
        if user:
            user_id = user[0]
            # Update last login
            cursor.execute('''
                UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?
            ''', (user_id,))
            
            # Create new session
            import uuid
            session_token = str(uuid.uuid4())
            cursor.execute('''
                INSERT INTO user_sessions (user_id, session_token, ip_address, user_agent)
                VALUES (?, ?, ?, ?)
            ''', (user_id, session_token, '127.0.0.1', 'MediLink App'))
            
            conn.commit()
            
            user_info = {
                'id': user[0],
                'email': user[1],
                'user_type': user[2],
                'first_name': user[3],
                'last_name': user[4],
                'last_login': user[5]
            }
            
            conn.close()
            return user_info
        
        conn.close()
        return None
    
    def get_user_sessions(self, user_id: int) -> List[Dict]:
        """Get login history for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT session_token, login_time, logout_time, ip_address, user_agent
            FROM user_sessions 
            WHERE user_id = ? 
            ORDER BY login_time DESC 
            LIMIT 10
        ''', (user_id,))
        
        sessions = []
        for row in cursor.fetchall():
            sessions.append({
                'session_token': row[0],
                'login_time': row[1],
                'logout_time': row[2],
                'ip_address': row[3],
                'user_agent': row[4]
            })
        
        conn.close()
        return sessions
    
    def get_patient_prescriptions(self, patient_id: int) -> List[Dict]:
        """Get active prescriptions for a patient"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.medication_name, p.dosage, p.frequency, p.refills_remaining,
                   p.instructions, p.prescribed_date, u.first_name, u.last_name
            FROM prescriptions p
            JOIN users u ON p.doctor_id = u.id
            WHERE p.patient_id = ? AND p.is_active = 1
            ORDER BY p.prescribed_date DESC
        ''', (patient_id,))
        
        prescriptions = []
        for row in cursor.fetchall():
            prescriptions.append({
                'medication': row[0],
                'dosage': row[1],
                'frequency': row[2],
                'refills': row[3],
                'instructions': row[4],
                'prescribed_date': row[5],
                'doctor_name': f"Dr. {row[6]} {row[7]}"
            })
        
        conn.close()
        return prescriptions
    
    def save_mri_analysis(self, patient_id: int, file_name: str, analysis_results: Dict) -> int:
        """Save MRI analysis results to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO mri_analysis (patient_id, file_name, analysis_results, 
                                    tumor_detected, tumor_type, confidence_score, ai_model_version)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            patient_id,
            file_name,
            json.dumps(analysis_results),
            analysis_results.get('tumor_detected', False),
            analysis_results.get('tumor_type', ''),
            analysis_results.get('confidence', 0),
            'MediLink-AI v2.1'
        ))
        
        analysis_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return analysis_id
    
    def get_mri_analysis_history(self, patient_id: int) -> List[Dict]:
        """Get MRI analysis history for a patient"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT file_name, tumor_detected, tumor_type, confidence_score, 
                   analysis_date, reviewed_by_doctor
            FROM mri_analysis 
            WHERE patient_id = ? 
            ORDER BY analysis_date DESC
        ''', (patient_id,))
        
        history = []
        for row in cursor.fetchall():
            history.append({
                'file_name': row[0],
                'tumor_detected': row[1],
                'tumor_type': row[2],
                'confidence_score': row[3],
                'analysis_date': row[4],
                'reviewed_by_doctor': row[5]
            })
        
        conn.close()
        return history
    
    def get_recent_activity(self, user_id: int) -> List[Dict]:
        """Get recent activity for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        activities = []
        
        # Get recent MRI analyses
        cursor.execute('''
            SELECT 'mri_analysis' as type, file_name as description, analysis_date as date
            FROM mri_analysis 
            WHERE patient_id = ? 
            ORDER BY analysis_date DESC 
            LIMIT 5
        ''', (user_id,))
        
        for row in cursor.fetchall():
            activities.append({
                'type': row[0],
                'description': f"MRI scan analyzed: {row[1]}",
                'date': row[2]
            })
        
        # Get recent prescriptions
        cursor.execute('''
            SELECT 'prescription' as type, medication_name as description, prescribed_date as date
            FROM prescriptions 
            WHERE patient_id = ? 
            ORDER BY prescribed_date DESC 
            LIMIT 5
        ''', (user_id,))
        
        for row in cursor.fetchall():
            activities.append({
                'type': row[0],
                'description': f"Prescription added: {row[1]}",
                'date': row[2]
            })
        
        # Sort by date
        activities.sort(key=lambda x: x['date'], reverse=True)
        
        conn.close()
        return activities[:10]
    
    def get_all_users(self) -> List[Dict]:
        """Get all users for admin purposes"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, email, user_type, first_name, last_name, created_at, last_login
            FROM users 
            WHERE is_active = 1
            ORDER BY created_at DESC
        ''')
        
        users = []
        for row in cursor.fetchall():
            users.append({
                'id': row[0],
                'email': row[1],
                'user_type': row[2],
                'first_name': row[3],
                'last_name': row[4],
                'created_at': row[5],
                'last_login': row[6]
            })
        
        conn.close()
        return users
    
    def get_all_patients(self) -> List[Dict]:
        """Get all patients for doctor dashboard"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT u.id, u.first_name, u.last_name, u.email, u.last_login,
                   COUNT(m.id) as mri_count
            FROM users u
            LEFT JOIN mri_analysis m ON u.id = m.patient_id
            WHERE u.user_type = 'patient' AND u.is_active = 1
            GROUP BY u.id
            ORDER BY u.last_login DESC
        ''')
        
        patients = []
        for row in cursor.fetchall():
            patients.append({
                'id': row[0],
                'name': f"{row[1]} {row[2]}",
                'email': row[3],
                'last_visit': row[4] or 'Never',
                'mri_count': row[5],
                'status': 'active'
            })
        
        conn.close()
        return patients
    
    def get_analytics_data(self) -> Dict:
        """Get analytics data for doctor dashboard"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get tumor detection rate
        cursor.execute('''
            SELECT 
                COUNT(*) as total_scans,
                SUM(CASE WHEN tumor_detected = 1 THEN 1 ELSE 0 END) as tumor_detected_count
            FROM mri_analysis
        ''')
        
        scan_data = cursor.fetchone()
        total_scans = scan_data[0] if scan_data[0] else 1
        tumor_detected = scan_data[1] if scan_data[1] else 0
        tumor_detection_rate = (tumor_detected / total_scans) * 100 if total_scans > 0 else 0
        
        # Get patients this month
        cursor.execute('''
            SELECT COUNT(*) 
            FROM users 
            WHERE user_type = 'patient' 
            AND created_at >= date('now', 'start of month')
        ''')
        patients_this_month = cursor.fetchone()[0]
        
        analytics = {
            'tumor_detection_rate': round(tumor_detection_rate, 1),
            'ai_accuracy': 94.6,  # From model specs
            'patients_this_month': patients_this_month,
            'scans_processed': total_scans
        }
        
        conn.close()
        return analytics
    
    def get_database_overview(self) -> Dict:
        """Get overview of all database tables for debugging"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        overview = {}
        
        # Get table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            overview[table] = {'count': count}
            
            # Get sample data
            cursor.execute(f"SELECT * FROM {table} LIMIT 3")
            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchall()
            overview[table]['columns'] = columns
            overview[table]['sample_data'] = rows
        
        conn.close()
        return overview

# Initialize database instance
db = MediLinkDatabase()