import json
from playwright.sync_api import sync_playwright

def scrape():
    """
    Main scraping function using Playwright sync API.
    Includes browser setup, navigation, and JSON output writing.
    """
    # Initialize Playwright
    with sync_playwright() as p:    
        # Browser setup
        browser = p.chromium.launch(
            headless=False,  #set to false for visible browser
        )
        
        # Create browser context with optional settings
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        
        # Create a new page
        page = context.new_page()
        
        try:
            #navigation to the target url
            target_url = "https://ekantipur.com"  #target url to scrape
            print(f"Navigating to: {target_url}")  #print the target url
            page.goto(target_url, timeout=60000, wait_until="domcontentloaded")  #goto the target url and wait for page to load completely

            page.wait_for_load_state("domcontentloaded")  #wait for page to load completely

            data = {
                "entertainment_news": [],  #entertainment news list
                "cartoon_of_the_day": {}  #cartoon of the day dictionary
            }

            #Extract Cartoon of the Day directly from the homepage

            try:
                cartoon_section = page.locator("div.cartoon-section").first
                
                # Check if cartoon section exists
                if cartoon_section.count() == 0:
                    raise Exception("Cartoon section not found")

                #safe extraction of cartoon image url
                cartoon_image_url = None  #initialize cartoon image url to None
                try:
                    cartoon_img = cartoon_section.locator("img").first
                    if cartoon_img.count() > 0:  #check if cartoon image exists
                        cartoon_img.wait_for(timeout=10000, state="visible")
                        cartoon_image_url = (
                            cartoon_img.get_attribute("src")  #get the src attribute of the cartoon image
                            or cartoon_img.get_attribute("data-src")  #get the data-src attribute of the cartoon image
                            or cartoon_img.get_attribute("data-original")  #get the data-original attribute of the cartoon image
                        )
                except Exception as img_e:
                    print(f"Could not extract cartoon image: {img_e}")

                # Default values
                cartoon_title = None
                cartoon_author = None

                #safe extraction of cartoon title and author
                try:
                    section_text = cartoon_section.inner_text()  #get the inner text of the cartoon section
                    if section_text:
                        for line in section_text.splitlines():  #split the section text into lines
                            line = line.strip()
                            if "-" in line and "कार्टुन" not in line:
                                parts = line.split("-", 1)  #split the line into two parts
                                if len(parts) == 2:
                                    cartoon_title = parts[0].strip().replace("!", "")  #strip the first part and replace ! with empty string
                                    cartoon_author = parts[1].strip()  #strip the second part
                                    break
                except Exception as text_e:
                    print(f"Could not extract cartoon text: {text_e}")
                
                print(f"Cartoon of the day: Title: {cartoon_title}, Image: {cartoon_image_url}, Author: {cartoon_author}")

                print("Cartoon of the day extracted successfully")

                data["cartoon_of_the_day"] = {
                    "title": cartoon_title,  #add the cartoon title to the dictionary
                    "image_url": cartoon_image_url,  #add the cartoon image url to the dictionary
                    "author": cartoon_author  #add the cartoon author to the dictionary
                }

            except Exception as e:
                print("Cartoon not found on homepage:", e)
                data["cartoon_of_the_day"] = {
                    "title": None,
                    "image_url": None,
                    "author": None
                }

            #safe navigation to entertainment section
            try:
                entertainment_link = page.get_by_role("link", name="मनोरञ्जन").first  #get the first link with the role link and name "मनोरञ्जन"
                if entertainment_link.count() > 0:  #check if the entertainment link exists
                    entertainment_link.wait_for(state="visible", timeout=10000)  #wait for the entertainment link to be visible
                    entertainment_link.click()  #click the entertainment link
                    page.wait_for_load_state("domcontentloaded", timeout=30000)  #wait for the page to load completely
                    print(f"Successfully navigated to: {page.url}")  #print the url of the page
                else:
                    print("Warning: Entertainment link not found, continuing with homepage")  #print a warning message
            except Exception as nav_e:
                print(f"Could not navigate to entertainment section: {nav_e}")  #print an error message
                print("Continuing with homepage data extraction...")  #print a message

            cards = page.locator("article")  #get the locator for the article cards
            cards_count = cards.count()  #get the number of article cards
            
            if cards_count == 0:  #check if there are no article cards
                print("Warning: No article cards found on the page")  #print a warning message
            else:
                cards_count = min(cards_count, 5)  #get the minimum of the number of article cards and 5
                print(f"Found article cards: {cards_count}")  #print the number of article cards

            for i in range(cards_count):
                try:
                    card = cards.nth(i)  # get the i-th card
                    
                    #safe extraction of title   
                    title = None  #initialize title to None
                    try:
                        title_locator = card.locator("h2")  #get the locator for the title
                        if title_locator.count() > 0:  #check if the title locator exists
                            title = title_locator.first.text_content()  #get the text content of the title
                    except Exception as title_e:
                        print(f"Could not extract title for card {i}: {title_e}")

                    #safe extraction of article link
                    article_link = None  #initialize article link to None
                    try:
                        link_locator = card.locator("a").first  #get the locator for the article link
                        if link_locator.count() > 0:  #check if the link locator exists
                            article_link = link_locator.get_attribute("href")  #get the href attribute of the link
                            if article_link and not article_link.startswith("http"):  #check if the article link starts with http
                                article_link = "https://ekantipur.com" + article_link  #add the ekantipur.com to the article link
                    except Exception as link_e:
                        print(f"Could not extract link for card {i}: {link_e}")

                    author = None  #initialize author to None
                    category = None  #initialize category to None
                    original_image_url = None  #initialize original image url to None

                    #safe extraction of author and category from the article page
                    if article_link:
                        # Open article in a new tab/context to not lose current list
                        article_page = context.new_page()  #create a new page
                        try:
                            article_page.goto(article_link, timeout=30000, wait_until="domcontentloaded")  #goto the article link and wait for page to load completely
                            
                            #safe extraction of author
                            try:
                                author_locator = article_page.locator("div.author a")  #get the locator for the author
                                if author_locator.count() > 0:  #check if the author locator exists
                                    author_text = author_locator.first.text_content()  #get the text content of the author
                                    author = author_text.strip() if author_text else None  #strip the author text and set it to the author variable
                            except Exception as author_e:
                                print(f"Could not extract author from {article_link}: {author_e}")
                            
                            #safe extraction of category
                            try:
                                category_locator = article_page.locator("div.cat_name a")  #get the locator for the category
                                if category_locator.count() > 0:  #check if the category locator exists
                                    category_text = category_locator.first.text_content()  #get the text content of the category
                                    category = category_text.strip() if category_text else None  #strip the category text and set it to the category variable
                            except Exception as cat_e:
                                print(f"Could not extract category from {article_link}: {cat_e}")
                            
                            #safe extraction of original image
                            try:
                                og_img = article_page.locator("meta[property='og:image']").first  #get the locator for the original image
                                if og_img.count() > 0:  #check if the original image locator exists
                                    original_image_url = og_img.get_attribute("content")  #get the content attribute of the original image
                            except Exception:
                                pass
                            
                            #fallback: find the main/article image inside figure or similar
                            if not original_image_url:
                                try:
                                    figure_img = article_page.locator("figure img").first  #get the locator for the figure image
                                    if figure_img.count() > 0:  #check if the figure image locator exists
                                        original_image_url = (
                                            figure_img.get_attribute("src")  #get the src attribute of the figure image
                                            or figure_img.get_attribute("data-src")  #get the data-src attribute of the figure image
                                        )
                                except Exception as figure_e:
                                    pass
                        except Exception as ae:
                            print(f"Failed to extract data from {article_link}: {ae}")  #print an error message
                        finally:
                            article_page.close()  #close the article page

                    #fallback: if no article image, use thumbnail from listing
                    if not original_image_url:
                        try:
                            img_element = card.locator("img").first  #get the locator for the image
                            if img_element.count() > 0:  #check if the image locator exists
                                original_image_url = (
                                    img_element.get_attribute("src")  #get the src attribute of the image
                                    or img_element.get_attribute("data-src")  #get the data-src attribute of the image
                                )
                        except Exception as img_e:
                            print(f"Could not extract thumbnail image for card {i}: {img_e}")  #print an error message

                    print(f"Card {i+1}: Title: {title}, Image: {original_image_url}, Author: {author}, Category: {category}")  #print the card details
                    
                    data["entertainment_news"].append({
                        "title": title.strip() if title else None,  #strip the title and set it to the title variable
                        "image_url": original_image_url,  #add the original image url to the dictionary
                        "category": category,  #add the category to the dictionary
                        "author": author  #add the author to the dictionary
                    })
                    
                except Exception as card_e:
                    print(f"Error processing card {i}: {card_e}")  #print an error message
                    # Continue with next card even if this one fails
                    continue  #continue with the next card

            
            #safe file writing
            output_file = "output.json"
            try:
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)  #dump the data to the file
                print(f"Data saved to {output_file}")  #print the output file   
                print(f"Entertainment articles scraped: {len(data.get('entertainment_news', []))}")  #print the number of entertainment articles scraped
            except Exception as file_e:
                print(f"Error saving output file: {file_e}")  #print an error message


        except Exception as e:
            print(f"Error occurred: {e}")
            import traceback
            traceback.print_exc()  #print the traceback of the error
            
            #safe file writing of error information to JSON
            try:
                error_data = {
                    "error": str(e),  #convert the error to a string
                    "url": target_url if 'target_url' in locals() else "unknown"  #get the target url if it is in the locals
                }
                with open("error.json", "w", encoding="utf-8") as f:
                    json.dump(error_data, f, indent=2, ensure_ascii=False)
            except Exception as error_file_e:
                print(f"Could not save error file: {error_file_e}")
        
        finally:
            #clean up
            browser.close()


if __name__ == "__main__":
    scrape()
