import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { 
  Activity, 
  Heart, 
  Thermometer, 
  Droplets, 
  Calendar, 
  Pill, 
  FileText, 
  Plus,
  ArrowRight,
  AlertCircle,
  Brain,
  Clock,
  User
} from 'lucide-react';

const PatientDashboard = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [patientData, setPatientData] = useState(null);
  const [mriHistory, setMriHistory] = useState([]);
  const [recentActivity, setRecentActivity] = useState([]);

  useEffect(() => {
    // Fetch patient data from backend
    fetchPatientData();
    fetchMRIHistory();
    fetchRecentActivity();
  }, []);

  const fetchPatientData = async () => {
    try {
      const response = await fetch('/api/patient-data');
      const data = await response.json();
      setPatientData(data);
    } catch (error) {
      console.error('Error fetching patient data:', error);
    }
  };

  const fetchMRIHistory = async () => {
    try {
      const response = await fetch('/api/mri-history');
      const data = await response.json();
      if (data.success) {
        setMriHistory(data.history);
      }
    } catch (error) {
      console.error('Error fetching MRI history:', error);
    }
  };

  const fetchRecentActivity = async () => {
    try {
      const response = await fetch('/api/recent-activity');
      const data = await response.json();
      if (data.success) {
        setRecentActivity(data.activities);
      }
    } catch (error) {
      console.error('Error fetching recent activity:', error);
    }
  };

  if (!patientData) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Welcome back, {patientData.patient.name}</h1>
          <p className="text-gray-600 mt-2">Here's an overview of your health information and recent activity.</p>
        </div>

        {/* Tab Navigation */}
        <div className="mb-8">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8">
              <button 
                onClick={() => setActiveTab('overview')}
                className={`py-2 px-1 text-sm font-medium ${
                  activeTab === 'overview' 
                    ? 'border-b-2 border-blue-500 text-blue-600' 
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                Overview
              </button>
              <button 
                onClick={() => setActiveTab('health-metrics')}
                className={`py-2 px-1 text-sm font-medium ${
                  activeTab === 'health-metrics' 
                    ? 'border-b-2 border-blue-500 text-blue-600' 
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                Health Metrics
              </button>
              <button 
                onClick={() => setActiveTab('recent-activity')}
                className={`py-2 px-1 text-sm font-medium ${
                  activeTab === 'recent-activity' 
                    ? 'border-b-2 border-blue-500 text-blue-600' 
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                Recent Activity
              </button>
            </nav>
          </div>
        </div>

        {/* Tab Content */}
        {activeTab === 'overview' && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Left Column - Health Summary & Appointments */}
            <div className="lg:col-span-2 space-y-6">
              {/* Health Summary */}
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center justify-between mb-6">
                  <h2 className="text-xl font-semibold text-gray-900 flex items-center">
                    <Activity className="h-5 w-5 text-blue-600 mr-2" />
                    Health Summary
                  </h2>
                  <Link to="#" className="text-blue-600 text-sm hover:text-blue-700 flex items-center">
                    View full health report
                    <ArrowRight className="h-4 w-4 ml-1" />
                  </Link>
                </div>

                <div className="grid grid-cols-2 gap-6">
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <div className="p-2 bg-green-100 rounded-lg">
                          <Activity className="h-5 w-5 text-green-600" />
                        </div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">Blood Pressure</p>
                          <p className="text-xl font-bold text-green-600">
                            {patientData.health_metrics.blood_pressure.systolic}/{patientData.health_metrics.blood_pressure.diastolic} mmHg
                          </p>
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <div className="p-2 bg-green-100 rounded-lg">
                          <Thermometer className="h-5 w-5 text-green-600" />
                        </div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">Temperature</p>
                          <p className="text-xl font-bold text-green-600">
                            {patientData.health_metrics.temperature.value}°{patientData.health_metrics.temperature.unit}
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <div className="p-2 bg-green-100 rounded-lg">
                          <Heart className="h-5 w-5 text-green-600" />
                        </div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">Heart Rate</p>
                          <p className="text-xl font-bold text-green-600">
                            {patientData.health_metrics.heart_rate.value} bpm
                          </p>
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <div className="p-2 bg-yellow-100 rounded-lg">
                          <Droplets className="h-5 w-5 text-yellow-600" />
                        </div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">Blood Glucose</p>
                          <p className="text-xl font-bold text-yellow-600">
                            {patientData.health_metrics.blood_glucose.value} {patientData.health_metrics.blood_glucose.unit}
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* MRI Analysis History */}
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center justify-between mb-6">
                  <h2 className="text-xl font-semibold text-gray-900 flex items-center">
                    <Brain className="h-5 w-5 text-blue-600 mr-2" />
                    MRI Analysis History
                  </h2>
                  <Link to="/mri-upload" className="text-blue-600 text-sm hover:text-blue-700">
                    Upload new scan
                  </Link>
                </div>

                {mriHistory.length > 0 ? (
                  <div className="space-y-4">
                    {mriHistory.slice(0, 3).map((analysis, index) => (
                      <div key={index} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                        <div className="flex items-center space-x-4">
                          <div className="w-12 h-12 bg-blue-600 rounded-full flex items-center justify-center">
                            <Brain className="h-6 w-6 text-white" />
                          </div>
                          <div>
                            <p className="font-semibold text-gray-900">{analysis.file_name}</p>
                            <p className="text-sm text-gray-600">
                              {analysis.tumor_detected ? analysis.tumor_type : 'Normal scan'}
                            </p>
                            <p className="text-xs text-gray-500">
                              Confidence: {analysis.confidence_score}%
                            </p>
                          </div>
                        </div>
                        <div className="text-right">
                          <p className="text-sm text-gray-600">
                            {new Date(analysis.analysis_date).toLocaleDateString()}
                          </p>
                          <span className={`inline-block px-2 py-1 text-xs rounded-full ${
                            analysis.tumor_detected 
                              ? 'bg-red-100 text-red-800' 
                              : 'bg-green-100 text-green-800'
                          }`}>
                            {analysis.tumor_detected ? 'Tumor Detected' : 'Normal'}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-8">
                    <Brain className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                    <p className="text-gray-600">No MRI scans uploaded yet</p>
                    <Link to="/mri-upload" className="text-blue-600 hover:text-blue-700 text-sm">
                      Upload your first scan
                    </Link>
                  </div>
                )}
              </div>
            </div>

            {/* Right Column - Prescriptions & Quick Actions */}
            <div className="space-y-6">
              {/* Active Prescriptions */}
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center justify-between mb-6">
                  <h2 className="text-lg font-semibold text-gray-900 flex items-center">
                    <Pill className="h-5 w-5 text-blue-600 mr-2" />
                    Active Prescriptions
                  </h2>
                  <Link to="#" className="text-blue-600 text-sm hover:text-blue-700 flex items-center">
                    View all
                    <ArrowRight className="h-4 w-4 ml-1" />
                  </Link>
                </div>

                <div className="space-y-4">
                  {patientData.prescriptions && patientData.prescriptions.length > 0 ? (
                    patientData.prescriptions.map((prescription, index) => (
                      <div key={index} className="p-4 bg-gray-50 rounded-lg">
                        <div className="flex justify-between items-start mb-2">
                          <p className="font-semibold text-gray-900">{prescription.medication}</p>
                          <span className="text-sm text-gray-600">Refills: {prescription.refills}</span>
                        </div>
                        <p className="text-sm text-gray-600">{prescription.dosage}</p>
                        <p className="text-sm text-gray-500">{prescription.frequency}</p>
                        {prescription.doctor_name && (
                          <p className="text-xs text-gray-400 mt-1">Prescribed by: {prescription.doctor_name}</p>
                        )}
                      </div>
                    ))
                  ) : (
                    <div className="text-center py-4">
                      <Pill className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                      <p className="text-gray-600 text-sm">No active prescriptions</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Quick Actions */}
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <h2 className="text-lg font-semibold text-gray-900 mb-6">Quick Actions</h2>
                
                <div className="space-y-3">
                  <Link 
                    to="/book-appointment" 
                    className="w-full flex items-center justify-between p-3 bg-blue-50 text-blue-700 rounded-lg hover:bg-blue-100 transition-colors"
                  >
                    <span className="flex items-center">
                      <Plus className="h-4 w-4 mr-2" />
                      Book new appointment
                    </span>
                    <ArrowRight className="h-4 w-4" />
                  </Link>

                  <Link 
                    to="/mri-upload" 
                    className="w-full flex items-center justify-between p-3 bg-purple-50 text-purple-700 rounded-lg hover:bg-purple-100 transition-colors"
                  >
                    <span className="flex items-center">
                      <Brain className="h-4 w-4 mr-2" />
                      Upload MRI scan
                    </span>
                    <ArrowRight className="h-4 w-4" />
                  </Link>

                  <Link 
                    to="#" 
                    className="w-full flex items-center justify-between p-3 bg-green-50 text-green-700 rounded-lg hover:bg-green-100 transition-colors"
                  >
                    <span className="flex items-center">
                      <Pill className="h-4 w-4 mr-2" />
                      Request prescription refill
                    </span>
                    <ArrowRight className="h-4 w-4" />
                  </Link>

                  <Link 
                    to="#" 
                    className="w-full flex items-center justify-between p-3 bg-orange-50 text-orange-700 rounded-lg hover:bg-orange-100 transition-colors"
                  >
                    <span className="flex items-center">
                      <FileText className="h-4 w-4 mr-2" />
                      View medical records
                    </span>
                    <ArrowRight className="h-4 w-4" />
                  </Link>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'health-metrics' && (
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-6">Detailed Health Metrics</h2>
            
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="p-6 bg-green-50 rounded-lg border border-green-200">
                <div className="flex items-center space-x-3 mb-4">
                  <Activity className="h-8 w-8 text-green-600" />
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">Blood Pressure</h3>
                    <p className="text-2xl font-bold text-green-600">
                      {patientData.health_metrics.blood_pressure.systolic}/{patientData.health_metrics.blood_pressure.diastolic}
                    </p>
                    <p className="text-sm text-gray-600">mmHg</p>
                  </div>
                </div>
                <span className="inline-block px-3 py-1 text-sm bg-green-100 text-green-800 rounded-full">
                  {patientData.health_metrics.blood_pressure.status}
                </span>
              </div>

              <div className="p-6 bg-green-50 rounded-lg border border-green-200">
                <div className="flex items-center space-x-3 mb-4">
                  <Heart className="h-8 w-8 text-green-600" />
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">Heart Rate</h3>
                    <p className="text-2xl font-bold text-green-600">
                      {patientData.health_metrics.heart_rate.value}
                    </p>
                    <p className="text-sm text-gray-600">bpm</p>
                  </div>
                </div>
                <span className="inline-block px-3 py-1 text-sm bg-green-100 text-green-800 rounded-full">
                  {patientData.health_metrics.heart_rate.status}
                </span>
              </div>

              <div className="p-6 bg-green-50 rounded-lg border border-green-200">
                <div className="flex items-center space-x-3 mb-4">
                  <Thermometer className="h-8 w-8 text-green-600" />
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">Temperature</h3>
                    <p className="text-2xl font-bold text-green-600">
                      {patientData.health_metrics.temperature.value}
                    </p>
                    <p className="text-sm text-gray-600">°{patientData.health_metrics.temperature.unit}</p>
                  </div>
                </div>
                <span className="inline-block px-3 py-1 text-sm bg-green-100 text-green-800 rounded-full">
                  {patientData.health_metrics.temperature.status}
                </span>
              </div>

              <div className="p-6 bg-yellow-50 rounded-lg border border-yellow-200">
                <div className="flex items-center space-x-3 mb-4">
                  <Droplets className="h-8 w-8 text-yellow-600" />
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">Blood Glucose</h3>
                    <p className="text-2xl font-bold text-yellow-600">
                      {patientData.health_metrics.blood_glucose.value}
                    </p>
                    <p className="text-sm text-gray-600">{patientData.health_metrics.blood_glucose.unit}</p>
                  </div>
                </div>
                <span className="inline-block px-3 py-1 text-sm bg-yellow-100 text-yellow-800 rounded-full">
                  {patientData.health_metrics.blood_glucose.status}
                </span>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'recent-activity' && (
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-6">Recent Activity</h2>
            
            <div className="space-y-4">
              {patientData.login_history && patientData.login_history.length > 0 ? (
                patientData.login_history.map((session, index) => (
                  <div key={index} className="flex items-center space-x-4 p-4 bg-gray-50 rounded-lg">
                    <div className="w-10 h-10 bg-blue-600 rounded-full flex items-center justify-center">
                      <User className="h-5 w-5 text-white" />
                    </div>
                    <div className="flex-1">
                      <p className="font-medium text-gray-900">Login Session</p>
                      <p className="text-sm text-gray-600">
                        {new Date(session.login_time).toLocaleString()}
                      </p>
                      {session.ip_address && (
                        <p className="text-xs text-gray-500">IP: {session.ip_address}</p>
                      )}
                    </div>
                    <div className="text-right">
                      <span className="inline-block px-2 py-1 text-xs bg-green-100 text-green-800 rounded-full">
                        Active
                      </span>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-center py-8">
                  <Clock className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-gray-600">No recent activity</p>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default PatientDashboard;