import React, { useState, useEffect } from 'react';
import { 
  Users, 
  Calendar, 
  FileText, 
  AlertCircle, 
  TrendingUp, 
  Clock,
  Brain,
  Search,
  BarChart3,
  PieChart,
  Activity
} from 'lucide-react';

const DoctorDashboard = () => {
  const [doctorData, setDoctorData] = useState(null);
  const [allPatients, setAllPatients] = useState([]);
  const [analytics, setAnalytics] = useState(null);

  useEffect(() => {
    fetchDoctorData();
    fetchAllPatients();
    fetchAnalytics();
  }, []);

  const fetchDoctorData = async () => {
    try {
      const response = await fetch('/api/doctor-data');
      const data = await response.json();
      setDoctorData(data);
    } catch (error) {
      console.error('Error fetching doctor data:', error);
    }
  };

  const fetchAllPatients = async () => {
    try {
      const response = await fetch('/api/all-patients');
      const data = await response.json();
      if (data.success) {
        setAllPatients(data.patients);
      }
    } catch (error) {
      console.error('Error fetching patients:', error);
    }
  };

  const fetchAnalytics = async () => {
    try {
      const response = await fetch('/api/analytics-dashboard');
      const data = await response.json();
      if (data.success) {
        setAnalytics(data.analytics);
      }
    } catch (error) {
      console.error('Error fetching analytics:', error);
    }
  };

  if (!doctorData) {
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
          <h1 className="text-3xl font-bold text-gray-900">Doctor Dashboard</h1>
          <p className="text-gray-600 mt-2">Manage your patients and appointments efficiently.</p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <div className="flex items-center">
              <div className="p-2 bg-blue-100 rounded-lg">
                <Users className="h-6 w-6 text-blue-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total Patients</p>
                <p className="text-2xl font-bold text-gray-900">{doctorData.stats.total_patients}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <div className="flex items-center">
              <div className="p-2 bg-green-100 rounded-lg">
                <Calendar className="h-6 w-6 text-green-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Today's Appointments</p>
                <p className="text-2xl font-bold text-gray-900">{doctorData.stats.todays_appointments}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <div className="flex items-center">
              <div className="p-2 bg-yellow-100 rounded-lg">
                <Brain className="h-6 w-6 text-yellow-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">MRI Scans Analyzed</p>
                <p className="text-2xl font-bold text-gray-900">{doctorData.stats.mri_scans_analyzed}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <div className="flex items-center">
              <div className="p-2 bg-red-100 rounded-lg">
                <AlertCircle className="h-6 w-6 text-red-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Urgent Cases</p>
                <p className="text-2xl font-bold text-gray-900">{doctorData.stats.urgent_cases}</p>
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Today's Schedule */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-semibold text-gray-900">Today's Schedule</h2>
                <div className="flex items-center space-x-2">
                  <button className="p-2 text-gray-400 hover:text-gray-600">
                    <Search className="h-5 w-5" />
                  </button>
                </div>
              </div>

              <div className="space-y-4">
                {doctorData.schedule.map((appointment, index) => (
                  <div key={index} className={`flex items-center justify-between p-4 rounded-lg border-l-4 ${
                    appointment.status === 'urgent' 
                      ? 'bg-yellow-50 border-yellow-500' 
                      : 'bg-blue-50 border-blue-500'
                  }`}>
                    <div className="flex items-center space-x-4">
                      <div className={`w-12 h-12 rounded-full flex items-center justify-center ${
                        appointment.status === 'urgent' ? 'bg-yellow-600' : 'bg-blue-600'
                      }`}>
                        <span className="text-white font-semibold text-sm">
                          {appointment.patient.split(' ').map(n => n[0]).join('')}
                        </span>
                      </div>
                      <div>
                        <p className="font-semibold text-gray-900">{appointment.patient}</p>
                        <p className="text-sm text-gray-600">{appointment.type}</p>
                        <div className="flex items-center space-x-2 mt-1">
                          <Clock className="h-4 w-4 text-gray-400" />
                          <span className="text-sm text-gray-500">{appointment.time}</span>
                        </div>
                      </div>
                    </div>
                    <div className="text-right">
                      <span className={`inline-block px-3 py-1 text-xs rounded-full ${
                        appointment.status === 'urgent' 
                          ? 'bg-yellow-100 text-yellow-800' 
                          : 'bg-green-100 text-green-800'
                      }`}>
                        {appointment.status}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Right Column - AI Analysis & Quick Actions */}
          <div className="space-y-6">
            {/* Recent AI Analysis */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <Brain className="h-5 w-5 text-blue-600 mr-2" />
                Recent AI Analysis
              </h2>
              
              <div className="space-y-3">
                {doctorData.ai_analysis.map((analysis, index) => (
                  <div key={index} className={`p-3 rounded-lg border-l-4 ${
                    analysis.status === 'urgent' 
                      ? 'bg-red-50 border-red-500' 
                      : analysis.status === 'clear'
                      ? 'bg-green-50 border-green-500'
                      : 'bg-yellow-50 border-yellow-500'
                  }`}>
                    <div className="flex justify-between items-start">
                      <div>
                        <p className="text-sm font-semibold text-gray-900">Patient: {analysis.patient}</p>
                        <p className={`text-xs font-medium ${
                          analysis.status === 'urgent' 
                            ? 'text-red-600' 
                            : analysis.status === 'clear'
                            ? 'text-green-600'
                            : 'text-yellow-600'
                        }`}>
                          {analysis.result}
                        </p>
                        <p className="text-xs text-gray-500">Confidence: {analysis.confidence}%</p>
                      </div>
                      <span className={`text-xs px-2 py-1 rounded ${
                        analysis.status === 'urgent' 
                          ? 'bg-red-100 text-red-800' 
                          : analysis.status === 'clear'
                          ? 'bg-green-100 text-green-800'
                          : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {analysis.status.toUpperCase()}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Quick Actions */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-6">Quick Actions</h2>
              
              <div className="space-y-3">
                <button 
                  onClick={() => setAllPatients(prev => [...prev])}
                  className="w-full flex items-center justify-between p-3 bg-blue-50 text-blue-700 rounded-lg hover:bg-blue-100 transition-colors"
                >
                  <span className="flex items-center">
                    <Users className="h-4 w-4 mr-2" />
                    View All Patients ({allPatients.length})
                  </span>
                </button>

                <button 
                  onClick={() => fetchAnalytics()}
                  className="w-full flex items-center justify-between p-3 bg-purple-50 text-purple-700 rounded-lg hover:bg-purple-100 transition-colors"
                >
                  <span className="flex items-center">
                    <BarChart3 className="h-4 w-4 mr-2" />
                    Analytics Dashboard
                  </span>
                </button>

                <button className="w-full flex items-center justify-between p-3 bg-green-50 text-green-700 rounded-lg hover:bg-green-100 transition-colors">
                  <span className="flex items-center">
                    <Brain className="h-4 w-4 mr-2" />
                    AI Analysis Queue
                  </span>
                </button>

                <button className="w-full flex items-center justify-between p-3 bg-orange-50 text-orange-700 rounded-lg hover:bg-orange-100 transition-colors">
                  <span className="flex items-center">
                    <FileText className="h-4 w-4 mr-2" />
                    Generate Reports
                  </span>
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Analytics Section */}
        {analytics && (
          <div className="mt-8 bg-white rounded-lg shadow-sm border border-gray-200 p-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-6 flex items-center">
              <TrendingUp className="h-6 w-6 text-blue-600 mr-2" />
              Analytics Dashboard
            </h2>
            
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="p-6 bg-blue-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <PieChart className="h-8 w-8 text-blue-600" />
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">Tumor Detection Rate</h3>
                    <p className="text-2xl font-bold text-blue-600">{analytics.tumor_detection_rate}%</p>
                  </div>
                </div>
              </div>

              <div className="p-6 bg-green-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <Activity className="h-8 w-8 text-green-600" />
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">AI Accuracy</h3>
                    <p className="text-2xl font-bold text-green-600">{analytics.ai_accuracy}%</p>
                  </div>
                </div>
              </div>

              <div className="p-6 bg-yellow-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <Users className="h-8 w-8 text-yellow-600" />
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">Patients This Month</h3>
                    <p className="text-2xl font-bold text-yellow-600">{analytics.patients_this_month}</p>
                  </div>
                </div>
              </div>

              <div className="p-6 bg-purple-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <Brain className="h-8 w-8 text-purple-600" />
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">Scans Processed</h3>
                    <p className="text-2xl font-bold text-purple-600">{analytics.scans_processed}</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* All Patients List */}
        {allPatients.length > 0 && (
          <div className="mt-8 bg-white rounded-lg shadow-sm border border-gray-200 p-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-6 flex items-center">
              <Users className="h-6 w-6 text-blue-600 mr-2" />
              All Patients ({allPatients.length})
            </h2>
            
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Patient
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Last Visit
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      MRI Scans
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {allPatients.map((patient, index) => (
                    <tr key={index}>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center">
                          <div className="w-10 h-10 bg-blue-600 rounded-full flex items-center justify-center">
                            <span className="text-white font-semibold text-sm">
                              {patient.name.split(' ').map(n => n[0]).join('')}
                            </span>
                          </div>
                          <div className="ml-4">
                            <div className="text-sm font-medium text-gray-900">{patient.name}</div>
                            <div className="text-sm text-gray-500">{patient.email}</div>
                          </div>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {patient.last_visit}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {patient.mri_count}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                          patient.status === 'active' 
                            ? 'bg-green-100 text-green-800' 
                            : 'bg-gray-100 text-gray-800'
                        }`}>
                          {patient.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default DoctorDashboard;