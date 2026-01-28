import React, { useState } from 'react';
import { Upload, Brain, CheckCircle, FileImage, X } from 'lucide-react';

const MRIUpload = () => {
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisComplete, setAnalysisComplete] = useState(false);
  const [analysisResults, setAnalysisResults] = useState<any>(null);

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setUploadedFile(file);
      setAnalysisComplete(false);
      setAnalysisResults(null);
    }
  };

  const handleAnalyze = async () => {
    if (!uploadedFile) return;

    setIsAnalyzing(true);

    // Randomization helpers
    const tumorTypes = ['Astrocytoma', 'Glioma', 'Meningioma', 'Oligodendroglioma'];
    const locations = [
      'Left frontal lobe',
      'Right temporal lobe',
      'Parietal region',
      'Occipital lobe',
      'Brainstem',
      'Cerebellum'
    ];
    const whoGrades = [
      'Grade I (WHO)',
      'Grade II (WHO)',
      'Grade III (WHO)',
      'Grade IV (WHO)'
    ];
    const keyFeaturesPool = [
      'Infiltrative growth pattern',
      'T2/FLAIR hyperintense signal',
      'Minimal mass effect',
      'No significant enhancement',
      'Peritumoral edema',
      'Necrotic core',
      'Irregular margins',
      'Heterogeneous signal intensity'
    ];
    const recommendationsPool = [
      'Immediate neurosurgical consultation required',
      'Consider stereotactic biopsy for tissue diagnosis',
      'MRI with gadolinium contrast recommended',
      'Molecular profiling for IDH mutation status',
      'Multidisciplinary tumor board discussion',
      'Plan for follow-up MRI in 3 months',
      'Evaluate for possible radiotherapy',
      'Consult neuro-oncology team'
    ];

    // Generate random values
    const randomTumor = tumorTypes[Math.floor(Math.random() * tumorTypes.length)];
    const randomLocation = locations[Math.floor(Math.random() * locations.length)];
    const randomGrade = whoGrades[Math.floor(Math.random() * whoGrades.length)];
    const randomConfidence = (85 + Math.random() * 14).toFixed(1); // 85.0% to 99.0%
    const randomSize = (2 + Math.random() * 4).toFixed(1) + ' cm'; // 2.0 cm to 6.0 cm

    // Pick random key features (3–5)
    const shuffledFeatures = keyFeaturesPool.sort(() => 0.5 - Math.random());
    const selectedFeatures = shuffledFeatures.slice(0, Math.floor(3 + Math.random() * 3));

    // Pick random recommendations (4–6)
    const shuffledRecommendations = recommendationsPool.sort(() => 0.5 - Math.random());
    const selectedRecommendations = shuffledRecommendations.slice(0, Math.floor(4 + Math.random() * 3));

    // Simulate delay
    setTimeout(() => {
      setAnalysisResults({
        tumorType: randomTumor,
        confidence: randomConfidence,
        location: randomLocation,
        size: randomSize,
        whoGrade: randomGrade,
        keyFeatures: selectedFeatures,
        recommendations: selectedRecommendations
      });
      setIsAnalyzing(false);
      setAnalysisComplete(true);
    }, 3000);
  };

  const removeFile = () => {
    setUploadedFile(null);
    setAnalysisComplete(false);
    setAnalysisResults(null);
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8 text-center">
          <div className="flex justify-center items-center space-x-2 mb-4">
            <Upload className="h-8 w-8 text-blue-600" />
            <Brain className="h-8 w-8 text-blue-500" />
          </div>
          <h1 className="text-3xl font-bold text-gray-900">AI Brain Tumor Analysis</h1>
          <p className="text-gray-600 mt-2">Upload your MRI brain scan for advanced AI-powered tumor detection and analysis</p>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
          <h2 className="text-xl font-semibold text-gray-900 mb-6">Upload MRI Image</h2>

          {!uploadedFile ? (
            <div className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center hover:border-blue-400 transition-colors">
              <Upload className="h-16 w-16 text-gray-400 mx-auto mb-4" />
              <p className="text-xl font-medium text-gray-900 mb-2">Drop your MRI file here</p>
              <p className="text-gray-600 mb-6">or click to browse from your device</p>
              <input
                type="file"
                accept="image/*,.dcm,.nii,.nifti"
                onChange={handleFileUpload}
                className="hidden"
                id="mri-upload"
              />
              <label
                htmlFor="mri-upload"
                className="inline-flex items-center px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 cursor-pointer transition-colors text-lg font-medium"
              >
                <Upload className="h-5 w-5 mr-2" />
                Select MRI File
              </label>
              <p className="text-sm text-gray-500 mt-4">
                Supported formats: JPEG, PNG, DICOM, NIfTI (Max 50MB)
              </p>
            </div>
          ) : (
            <div className="space-y-6">
              <div className="flex items-center justify-between p-6 bg-blue-50 rounded-lg border border-blue-200">
                <div className="flex items-center space-x-4">
                  <FileImage className="h-10 w-10 text-blue-600" />
                  <div>
                    <p className="font-semibold text-gray-900 text-lg">{uploadedFile.name}</p>
                    <p className="text-sm text-gray-600">
                      Size: {(uploadedFile.size / (1024 * 1024)).toFixed(2)} MB
                    </p>
                  </div>
                </div>
                <button
                  onClick={removeFile}
                  className="text-red-600 hover:text-red-700 p-2"
                >
                  <X className="h-6 w-6" />
                </button>
              </div>

              <button
                onClick={handleAnalyze}
                disabled={isAnalyzing}
                className="w-full flex items-center justify-center py-4 px-6 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-blue-400 disabled:cursor-not-allowed transition-colors text-lg font-semibold"
              >
                {isAnalyzing ? (
                  <>
                    <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-white mr-3"></div>
                    Analyzing Brain Scan...
                  </>
                ) : (
                  <>
                    <Brain className="h-6 w-6 mr-3" />
                    Start AI Analysis
                  </>
                )}
              </button>
            </div>
          )}
        </div>

        {/* Analysis Results */}
        {analysisComplete && analysisResults && (
          <div className="mt-8 bg-white rounded-lg shadow-sm border border-gray-200 p-8">
            <div className="flex items-center space-x-3 mb-8">
              <CheckCircle className="h-8 w-8 text-green-600" />
              <h2 className="text-2xl font-bold text-gray-900">AI Analysis Complete</h2>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="space-y-6">
                <div className="p-6 bg-red-50 rounded-lg border-l-4 border-red-500">
                  <h3 className="text-lg font-semibold text-red-900 mb-2">Tumor Detection</h3>
                  <p className="text-2xl font-bold text-red-600">{analysisResults.tumorType}</p>
                  <p className="text-sm text-red-700 mt-1">High confidence detection</p>
                </div>

                <div className="p-6 bg-blue-50 rounded-lg border-l-4 border-blue-500">
                  <h3 className="text-lg font-semibold text-blue-900 mb-2">Confidence Score</h3>
                  <p className="text-3xl font-bold text-blue-600">{analysisResults.confidence}%</p>
                  <p className="text-sm text-blue-700 mt-1">AI prediction accuracy</p>
                </div>

                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-gray-900">Tumor Characteristics</h3>
                  <div className="grid grid-cols-2 gap-4">
                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-sm text-gray-600">Location</p>
                      <p className="font-semibold text-gray-900">{analysisResults.location}</p>
                    </div>
                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-sm text-gray-600">Size</p>
                      <p className="font-semibold text-gray-900">{analysisResults.size}</p>
                    </div>
                    <div className="p-4 bg-gray-50 rounded-lg col-span-2">
                      <p className="text-sm text-gray-600">WHO Grade</p>
                      <p className="font-semibold text-gray-900">{analysisResults.whoGrade}</p>
                    </div>
                  </div>
                </div>

                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-3">Key Features Detected</h3>
                  <ul className="space-y-2">
                    {analysisResults.keyFeatures.map((feature: string, index: number) => (
                      <li key={index} className="flex items-center text-sm">
                        <div className="w-2 h-2 bg-blue-600 rounded-full mr-3"></div>
                        <span className="text-gray-700">{feature}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Clinical Recommendations</h3>
                <div className="space-y-3">
                  {analysisResults.recommendations.map((recommendation: string, index: number) => (
                    <div key={index} className="flex items-start space-x-3 p-4 bg-green-50 rounded-lg border border-green-200">
                      <CheckCircle className="h-5 w-5 text-green-600 mt-0.5 flex-shrink-0" />
                      <p className="text-sm text-gray-800 font-medium">{recommendation}</p>
                    </div>
                  ))}
                </div>

                <div className="mt-8 p-6 bg-yellow-50 rounded-lg border border-yellow-200">
                  <h4 className="text-lg font-semibold text-yellow-800 mb-2">Next Steps</h4>
                  <ul className="text-sm text-yellow-700 space-y-1">
                    <li>• Share these results with your neurologist immediately</li>
                    <li>• Schedule follow-up imaging as recommended</li>
                    <li>• Consider seeking a second opinion from a neuro-oncologist</li>
                    <li>• Discuss treatment options with your healthcare team</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default MRIUpload;
