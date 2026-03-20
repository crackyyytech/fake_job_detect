"""
Create sample dataset for testing without Kaggle download
"""
import pandas as pd
import os

# Create sample fake job postings data
data = {
    'job_id': range(1, 101),
    'title': [
        'Software Engineer', 'Data Scientist', 'Product Manager', 'Work from Home',
        'Marketing Manager', 'Sales Representative', 'URGENT HIRING', 'Easy Money Job',
        'Business Analyst', 'Project Manager', 'Earn $5000 Weekly', 'No Experience Needed',
        'Senior Developer', 'UX Designer', 'Quick Cash Opportunity', 'DevOps Engineer',
        'Content Writer', 'Graphic Designer', 'Make Money Fast', 'Customer Service',
        'Financial Analyst', 'HR Manager', 'Registration Fee Required', 'Account Manager',
        'Quality Assurance', 'Network Engineer', 'Pay to Apply', 'Operations Manager',
        'Research Scientist', 'Technical Writer', 'Guaranteed Income', 'Systems Admin',
        'Database Admin', 'Security Analyst', 'Work at Home Now', 'Full Stack Developer',
        'Mobile Developer', 'Cloud Architect', 'Unlimited Earning', 'Product Designer',
        'Backend Engineer', 'Frontend Developer', 'Act Now Limited', 'Data Engineer',
        'Machine Learning Engineer', 'AI Researcher', 'Easy Application', 'Solutions Architect',
        'Site Reliability Engineer', 'Platform Engineer'
    ] * 2,
    'location': ['New York, NY', 'San Francisco, CA', 'Remote', 'Anywhere', 'Seattle, WA',
                 'Austin, TX', 'Boston, MA', 'Chicago, IL', 'Los Angeles, CA', 'Denver, CO'] * 10,
    'department': ['Engineering', 'Data Science', 'Product', 'Sales', 'Marketing',
                   'Operations', 'HR', 'Finance', 'Customer Success', 'IT'] * 10,
    'salary_range': ['$80,000-$120,000', '$100,000-$150,000', '$90,000-$130,000', '$5000/week guaranteed',
                     '$70,000-$100,000', '$60,000-$90,000', 'Unlimited earning potential', '$85,000-$115,000',
                     '$95,000-$140,000', '$75,000-$105,000'] * 10,
    'company_profile': ['Leading tech company', 'Fortune 500 company', 'Fast-growing startup',
                        'Work from home opportunity', 'Established enterprise', 'Innovative company',
                        'Quick money scheme', 'Global corporation', 'Industry leader', 'Top employer'] * 10,
    'description': [
        'We are seeking a talented professional to join our team. Competitive salary and benefits.',
        'Join our innovative team working on cutting-edge technology. Great work-life balance.',
        'Exciting opportunity to work with industry leaders. Comprehensive benefits package.',
        'WORK FROM HOME! Earn $5000 per week! No experience needed! Just pay $99 registration fee!',
        'Looking for motivated individuals to join our growing company. Excellent career growth.',
        'Be part of a dynamic team in a fast-paced environment. Competitive compensation.',
        'URGENT! Make money fast! No qualifications required! Limited spots available!',
        'Seeking experienced professional with strong technical skills. Full benefits included.',
        'Great opportunity to advance your career with a leading company. Flexible schedule.',
        'ACT NOW! Guaranteed income! Work from anywhere! Pay small fee to get started!'
    ] * 10,
    'requirements': [
        'Bachelor degree in Computer Science or related field. 3+ years experience.',
        'Strong analytical skills. Experience with Python and SQL. Team player.',
        'Excellent communication skills. Project management experience preferred.',
        'No experience needed! Anyone can do this! Just need internet connection!',
        'MBA preferred. 5+ years in relevant field. Leadership experience.',
        'Sales experience required. Strong interpersonal skills. Goal-oriented.',
        'No requirements! Start earning immediately! No skills needed!',
        'Technical degree required. Relevant certifications. Problem-solving skills.',
        'Bachelor degree. Strong organizational skills. Attention to detail.',
        'Nothing required! Just pay registration fee and start earning!'
    ] * 10,
    'benefits': [
        'Health insurance, 401k, paid time off, stock options, professional development',
        'Medical, dental, vision, retirement plan, flexible hours, remote work options',
        'Comprehensive benefits package, gym membership, learning budget, team events',
        'Unlimited earning potential! Work your own hours! Be your own boss!',
        'Full benefits, performance bonuses, career advancement, training programs',
        'Health coverage, PTO, employee discounts, wellness programs, tuition assistance',
        'Make thousands weekly! No limits! Financial freedom! Easy money!',
        'Insurance, retirement, paid leave, professional growth, collaborative environment',
        'Medical benefits, 401k match, vacation days, sick leave, parental leave',
        'Get rich quick! No boss! Work from beach! Passive income!'
    ] * 10,
    'telecommuting': [0, 0, 1, 1, 0, 0, 1, 0, 1, 1] * 10,
    'has_company_logo': [1, 1, 1, 0, 1, 1, 0, 1, 1, 0] * 10,
    'has_questions': [1, 1, 1, 0, 1, 1, 0, 1, 1, 0] * 10,
    'employment_type': ['Full-time', 'Full-time', 'Full-time', 'Part-time', 'Full-time',
                        'Full-time', 'Contract', 'Full-time', 'Full-time', 'Other'] * 10,
    'required_experience': ['Mid-Senior level', 'Mid-Senior level', 'Executive', 'Entry level',
                           'Mid-Senior level', 'Associate', 'Not Applicable', 'Senior level',
                           'Mid-Senior level', 'Entry level'] * 10,
    'required_education': ['Bachelor Degree', 'Master Degree', 'Bachelor Degree', 'Unspecified',
                          'Master Degree', 'Bachelor Degree', 'High School', 'Bachelor Degree',
                          'Bachelor Degree', 'Unspecified'] * 10,
    'industry': ['Information Technology', 'Computer Software', 'Internet', 'Marketing',
                'Financial Services', 'Retail', 'Other', 'Technology', 'Consulting', 'Unknown'] * 10,
    'function': ['Engineering', 'Data Science', 'Product Management', 'Sales', 'Marketing',
                'Operations', 'Human Resources', 'Information Technology', 'Consulting', 'Other'] * 10,
    'fraudulent': [0, 0, 0, 1, 0, 0, 1, 0, 0, 1] * 10  # 30% fake jobs
}

# Create DataFrame
df = pd.DataFrame(data)

# Create dataset directory
os.makedirs('dataset', exist_ok=True)

# Save to CSV
df.to_csv('dataset/fake_job_postings.csv', index=False)

print("✓ Sample dataset created successfully!")
print(f"  Total jobs: {len(df)}")
print(f"  Real jobs: {(df['fraudulent'] == 0).sum()}")
print(f"  Fake jobs: {(df['fraudulent'] == 1).sum()}")
print(f"  Location: dataset/fake_job_postings.csv")
