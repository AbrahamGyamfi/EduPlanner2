import { GoogleGenerativeAI } from '@google/generative-ai';

// API key moved to backend environment variables for security
// All AI operations now go through the backend API
const API_KEY = 'MOVED_TO_BACKEND_ENV_VARIABLES';
const genAI = new GoogleGenerativeAI(API_KEY);

// Offline development: return fixed sample text instead of calling Gemini
const USE_FAKE_AI = process.env.REACT_APP_AI_PROVIDER === 'fake';

const FAKE_RESPONSES = {
  summary: `## Sample Summary (offline mode)

- Key concept: the main idea of the topic.
- Example: a simple case that shows the idea in use.
- Takeaway: review the definition and practise with examples.`,

  quiz: `1. Sample question 1: which option is correct?
A. Correct answer
B. Wrong answer
C. Wrong answer
D. Wrong answer
Correct answer: A
Explanation: Option A is always correct in offline mode.

2. Sample question 2: which option is correct?
A. Correct answer
B. Wrong answer
C. Wrong answer
D. Wrong answer
Correct answer: A
Explanation: Option A is always correct in offline mode.

3. Sample question 3: which option is correct?
A. Correct answer
B. Wrong answer
C. Wrong answer
D. Wrong answer
Correct answer: A
Explanation: Option A is always correct in offline mode.

4. Sample question 4: which option is correct?
A. Correct answer
B. Wrong answer
C. Wrong answer
D. Wrong answer
Correct answer: A
Explanation: Option A is always correct in offline mode.

5. Sample question 5: which option is correct?
A. Correct answer
B. Wrong answer
C. Wrong answer
D. Wrong answer
Correct answer: A
Explanation: Option A is always correct in offline mode.`,

  studyGuide: `## Sample Study Guide (offline mode)

- Overview: what the topic covers.
- Key terms: learn the main definitions.
- Study tip: practise a little every day.`,

  cwaAnalysis: `## Sample CWA Analysis (offline mode)

- Performance: this is sample text, not an analysis of your results.
- Recommendation: review your weakest course first.`,

  behaviorInsights: `## Sample Behavior Insights (offline mode)

- Consistency: this is sample text, not an analysis of your habits.
- Recommendation: study at the same time each day.`,
};

export const generateSummary = async (topic, content = '') => {
  if (USE_FAKE_AI) return FAKE_RESPONSES.summary;

  try {
    const model = genAI.getGenerativeModel({ model: "gemini-pro" });
    
    const prompt = `Generate a comprehensive summary about "${topic}".
    ${content ? `Consider this additional context:\n${content}\n\n` : ''}
    
    Please structure the summary with:
    1. Introduction to ${topic}
    2. Key concepts and main ideas
    3. Important details and examples
    4. Practical applications
    5. Summary and key takeaways
    
    Format the response in clear sections with bullet points where appropriate.`;
    
    const result = await model.generateContent(prompt);
    const response = await result.response;
    return response.text();
  } catch (error) {
    console.error('Error generating summary:', error);
    throw error;
  }
};

export const generateQuiz = async (topic, content = '') => {
  if (USE_FAKE_AI) return FAKE_RESPONSES.quiz;

  try {
    const model = genAI.getGenerativeModel({ model: "gemini-pro" });
    
    const prompt = `Create a quiz about "${topic}" with 5 multiple-choice questions.
    ${content ? `Base the questions on this content:\n${content}\n\n` : ''}
    
    Format each question exactly like this example:
    1. What is the capital of France?
    A. London
    B. Paris
    C. Berlin
    D. Madrid
    Correct answer: B
    Explanation: Paris is the capital and largest city of France.

    Please create 5 questions following this exact format.`;
    
    const result = await model.generateContent(prompt);
    const response = await result.response;
    return response.text();
  } catch (error) {
    console.error('Error generating quiz:', error);
    throw error;
  }
};

export const generateStudyGuide = async (topic, content = '') => {
  if (USE_FAKE_AI) return FAKE_RESPONSES.studyGuide;

  try {
    const model = genAI.getGenerativeModel({ model: "gemini-pro" });
    
    const prompt = `Create a comprehensive study guide for "${topic}".
    ${content ? `Consider this additional context:\n${content}\n\n` : ''}
    
    Please include:
    1. Topic Overview
    2. Key Concepts and Definitions
    3. Important Formulas or Principles
    4. Example Problems or Applications
    5. Common Misconceptions
    6. Study Tips and Strategies
    7. Practice Questions
    8. Additional Resources
    
    Format the guide with clear headers and bullet points for easy reading.`;
    
    const result = await model.generateContent(prompt);
    const response = await result.response;
    return response.text();
  } catch (error) {
    console.error('Error generating study guide:', error);
    throw error;
  }
};

export const analyzeCWA = async (studentData) => {
  if (USE_FAKE_AI) return FAKE_RESPONSES.cwaAnalysis;

  try {
    const model = genAI.getGenerativeModel({ model: "gemini-pro" });
    
    const prompt = `Analyze this student's academic performance and provide insights:
    ${JSON.stringify(studentData, null, 2)}
    
    Please provide:
    1. Current performance analysis
    2. Trends and patterns
    3. Areas of strength
    4. Areas needing improvement
    5. Specific recommendations for improvement
    6. Projected CWA range based on current performance`;
    
    const result = await model.generateContent(prompt);
    const response = await result.response;
    return response.text();
  } catch (error) {
    console.error('Error analyzing CWA:', error);
    throw error;
  }
};

export const generateBehaviorInsights = async (behaviorData) => {
  if (USE_FAKE_AI) return FAKE_RESPONSES.behaviorInsights;

  try {
    const model = genAI.getGenerativeModel({ model: "gemini-pro" });
    
    const prompt = `Analyze this student's behavior patterns and provide insights:
    ${JSON.stringify(behaviorData, null, 2)}
    
    Please provide:
    1. Study consistency analysis
    2. Time management patterns
    3. Engagement level assessment
    4. Specific recommendations for improvement
    5. Potential impact on academic performance`;
    
    const result = await model.generateContent(prompt);
    const response = await result.response;
    return response.text();
  } catch (error) {
    console.error('Error generating behavior insights:', error);
    throw error;
  }
}; 