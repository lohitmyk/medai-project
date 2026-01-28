import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Heart, Upload, Menu, X } from 'lucide-react';

const Navbar = () => {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const location = useLocation();
  
  const isLoggedIn = location.pathname.includes('dashboard');
  
  return (
    <nav className="bg-white shadow-sm border-b border-gray-100">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link to="/" className="flex items-center space-x-2">
            <Heart className="h-8 w-8 text-blue-600" />
            <span className="text-xl font-bold text-gray-900">MediLink</span>
          </Link>
          
          {!isLoggedIn ? (
            <>
              <div className="hidden md:flex items-center space-x-4">
                <Link to="/" className="text-gray-600 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                  Home
                </Link>
                <Link to="/patient-login" className="text-gray-600 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                  Patient Login
                </Link>
                <Link to="/doctor-login" className="text-gray-600 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                  Doctor Login
                </Link>
                <Link to="/mri-upload" className="bg-blue-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-blue-700 transition-colors flex items-center space-x-1">
                  <Upload className="h-4 w-4" />
                  <span>Upload MRI</span>
                </Link>
              </div>
              
              <div className="md:hidden">
                <button
                  onClick={() => setIsMenuOpen(!isMenuOpen)}
                  className="text-gray-600 hover:text-blue-600"
                >
                  {isMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
                </button>
              </div>
            </>
          ) : (
            <div className="flex items-center space-x-4">
              <Link to="/" className="text-gray-600 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                Home
              </Link>
              <span className="text-gray-600 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                Dashboard
              </span>
              <Link to="/book-appointment" className="text-gray-600 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                Book Appointments
              </Link>
              <Link to="/mri-upload" className="bg-blue-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-blue-700 transition-colors flex items-center space-x-1">
                <Upload className="h-4 w-4" />
                <span>Upload MRI</span>
              </Link>
              <span className="text-gray-600 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                Prescriptions
              </span>
              <Link to="/" className="text-gray-600 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                Logout
              </Link>
            </div>
          )}
        </div>
        
        {isMenuOpen && (
          <div className="md:hidden">
            <div className="px-2 pt-2 pb-3 space-y-1 sm:px-3 bg-white border-t">
              <Link to="/" className="block text-gray-600 hover:text-blue-600 px-3 py-2 rounded-md text-base font-medium">
                Home
              </Link>
              <Link to="/patient-login" className="block text-gray-600 hover:text-blue-600 px-3 py-2 rounded-md text-base font-medium">
                Patient Login
              </Link>
              <Link to="/doctor-login" className="block text-gray-600 hover:text-blue-600 px-3 py-2 rounded-md text-base font-medium">
                Doctor Login
              </Link>
              <Link to="/mri-upload" className="block bg-blue-600 text-white px-3 py-2 rounded-md text-base font-medium">
                Upload MRI
              </Link>
            </div>
          </div>
        )}
      </div>
    </nav>
  );
};

export default Navbar;