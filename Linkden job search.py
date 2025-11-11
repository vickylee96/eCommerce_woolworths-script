"""
LinkedIn Job Application Automation Script
This script automates searching and applying to jobs on LinkedIn with Easy Apply feature.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import random

# ========== CONFIGURATION ==========
LINKEDIN_EMAIL = "vickylee096@gmail.com"
LINKEDIN_PASSWORD = "Lerato159@"
JOB_SEARCH_KEYWORDS = "Python Developer"  # Change to your desired job
LOCATION = "Remote"  # Change to your preferred location
MAX_APPLICATIONS = 10  # Maximum number of applications to submit

# ========== SETUP ==========
options = webdriver.ChromeOptions()
options.add_argument('--start-maximized')
options.add_argument('--disable-blink-features=AutomationControlled')
driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 10)

def random_delay(min_sec=1, max_sec=3):
    """Add random delay to mimic human behavior"""
    time.sleep(random.uniform(min_sec, max_sec))

def login_to_linkedin():
    """Log in to LinkedIn"""
    print("Logging in to LinkedIn...")
    driver.get("https://www.linkedin.com/login")
    random_delay()
    
    try:
        # Enter email
        email_field = wait.until(EC.presence_of_element_located((By.ID, "username")))
        email_field.send_keys(LINKEDIN_EMAIL)
        random_delay(0.5, 1)
        
        # Enter password
        password_field = driver.find_element(By.ID, "password")
        password_field.send_keys(LINKEDIN_PASSWORD)
        random_delay(0.5, 1)
        
        # Click login button
        login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        login_button.click()
        
        print("Waiting for login to complete...")
        random_delay(3, 5)
        
        # Check if login was successful
        if "feed" in driver.current_url or "jobs" in driver.current_url:
            print("✓ Login successful!")
            return True
        else:
            print("⚠ Login may require verification. Please complete manually.")
            input("Press Enter after completing verification...")
            return True
            
    except Exception as e:
        print(f"✗ Login failed: {e}")
        return False

def search_jobs():
    """Search for jobs with Easy Apply filter"""
    print(f"\nSearching for '{JOB_SEARCH_KEYWORDS}' jobs in '{LOCATION}'...")
    
    # Navigate to jobs page
    driver.get("https://www.linkedin.com/jobs/")
    random_delay(2, 3)
    
    try:
        # Enter job search keywords
        search_field = wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[aria-label*='Search by title']")
        ))
        search_field.clear()
        search_field.send_keys(JOB_SEARCH_KEYWORDS)
        random_delay(1, 2)
        
        # Enter location
        location_field = driver.find_element(By.CSS_SELECTOR, "input[aria-label*='City']")
        location_field.clear()
        location_field.send_keys(LOCATION)
        random_delay(1, 2)
        location_field.send_keys(Keys.RETURN)
        
        print("Waiting for results to load...")
        random_delay(3, 4)
        
        # Apply Easy Apply filter
        try:
            easy_apply_filter = wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(., 'Easy Apply')]")
            ))
            easy_apply_filter.click()
            random_delay(2, 3)
            print("✓ Easy Apply filter activated")
        except:
            print("⚠ Could not find Easy Apply filter")
        
        return True
        
    except Exception as e:
        print(f"✗ Search failed: {e}")
        return False

def apply_to_jobs():
    """Apply to jobs with Easy Apply"""
    applications_sent = 0
    
    print(f"\nStarting application process (max {MAX_APPLICATIONS} applications)...\n")
    
    try:
        while applications_sent < MAX_APPLICATIONS:
            # Get all job cards
            job_cards = driver.find_elements(By.CSS_SELECTOR, "li.jobs-search-results__list-item")
            
            if not job_cards:
                print("No more jobs found.")
                break
            
            for index, job_card in enumerate(job_cards):
                if applications_sent >= MAX_APPLICATIONS:
                    break
                
                try:
                    # Scroll to job card
                    driver.execute_script("arguments[0].scrollIntoView(true);", job_card)
                    random_delay(1, 2)
                    
                    # Click on job card
                    job_card.click()
                    random_delay(2, 3)
                    
                    # Get job title
                    try:
                        job_title = driver.find_element(By.CSS_SELECTOR, "h2.job-details-jobs-unified-top-card__job-title").text
                        company_name = driver.find_element(By.CSS_SELECTOR, "a.job-details-jobs-unified-top-card__company-name").text
                    except:
                        job_title = "Unknown"
                        company_name = "Unknown"
                    
                    # Click Easy Apply button
                    try:
                        easy_apply_button = wait.until(EC.element_to_be_clickable(
                            (By.CSS_SELECTOR, "button.jobs-apply-button")
                        ))
                        easy_apply_button.click()
                        random_delay(2, 3)
                        
                        # Handle multi-step application
                        application_complete = False
                        max_steps = 5
                        current_step = 0
                        
                        while not application_complete and current_step < max_steps:
                            try:
                                # Look for "Next" button
                                next_button = driver.find_element(By.CSS_SELECTOR, "button[aria-label='Continue to next step']")
                                next_button.click()
                                random_delay(2, 3)
                                current_step += 1
                                
                            except NoSuchElementException:
                                # Look for "Review" or "Submit" button
                                try:
                                    submit_button = driver.find_element(By.CSS_SELECTOR, "button[aria-label='Submit application']")
                                    submit_button.click()
                                    random_delay(2, 3)
                                    application_complete = True
                                    applications_sent += 1
                                    print(f"✓ Applied to: {job_title} at {company_name}")
                                    
                                except NoSuchElementException:
                                    print(f"⚠ Could not complete application for: {job_title}")
                                    # Close modal if stuck
                                    try:
                                        close_button = driver.find_element(By.CSS_SELECTOR, "button[aria-label='Dismiss']")
                                        close_button.click()
                                        random_delay(1, 2)
                                    except:
                                        pass
                                    break
                        
                        # Close success modal if present
                        try:
                            close_modal = driver.find_element(By.CSS_SELECTOR, "button[aria-label='Dismiss']")
                            close_modal.click()
                            random_delay(1, 2)
                        except:
                            pass
                            
                    except TimeoutException:
                        print(f"⊘ No Easy Apply button for: {job_title}")
                        
                except Exception as e:
                    print(f"✗ Error processing job: {e}")
                    continue
            
            # Go to next page
            try:
                next_page_button = driver.find_element(By.CSS_SELECTOR, "button[aria-label='View next page']")
                next_page_button.click()
                print("\n→ Moving to next page...")
                random_delay(3, 4)
            except:
                print("\nNo more pages available.")
                break
                
    except Exception as e:
        print(f"\n✗ Application process error: {e}")
    
    return applications_sent

# ========== MAIN EXECUTION ==========
try:
    if login_to_linkedin():
        if search_jobs():
            total_applications = apply_to_jobs()
            print(f"\n{'='*50}")
            print(f"Job Application Summary")
            print(f"{'='*50}")
            print(f"Total applications sent: {total_applications}")
            print(f"{'='*50}\n")
        else:
            print("Could not perform job search.")
    else:
        print("Could not log in to LinkedIn.")
        
except KeyboardInterrupt:
    print("\n\nScript interrupted by user.")
    
finally:
    print("\nClosing browser in 5 seconds...")
    time.sleep(5)
    driver.quit()

    print("Done!")
