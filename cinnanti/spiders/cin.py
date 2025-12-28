import scrapy
import csv
from scrapy.crawler import CrawlerProcess


class SuperpagesSpider(scrapy.Spider):
    name = 'sup'
    
    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'ROBOTSTXT_OBEY': False,
        'CONCURRENT_REQUESTS': 1,
        'DOWNLOAD_DELAY': 2,
        'COOKIES_ENABLED': True,
        'FEED_FORMAT': 'csv',
        'FEED_URI': 'scraped_data.csv',
        'FEED_EXPORT_ENCODING': 'utf-8',
        'RETRY_ENABLED': True,
        'RETRY_TIMES': 5,
        'RETRY_HTTP_CODES': [500, 502, 503, 504, 408, 429, 403],
        'RETRY_PRIORITY_ADJUST': -1,
    }
    
    def __init__(self, *args, **kwargs):
        super(SuperpagesSpider, self).__init__(*args, **kwargs)
        self.results = []
        self.output_file = 'scraped_data.csv'
        
        # Create CSV file with headers
        with open(self.output_file, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['Detail_Url', 'Category_Url', 'name', 'phone', 'website', 'email']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
    
    def start_requests(self):
        """Read URLs from detail.csv and create requests"""
        try:
            with open('detail.csv', 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    detail_url = row.get('Detail_Url', '').strip()
                    category_url = row.get('Category_Url', '').strip()
                    
                    if detail_url:
                        yield scrapy.Request(
                            url=detail_url,
                            callback=self.parse,
                            meta={
                                'detail_url': detail_url,
                                'category_url': category_url
                            },
                            dont_filter=True
                        )
        except FileNotFoundError:
            self.logger.error("detail.csv file not found!")
    
    def parse(self, response):
        """Parse business details from page"""
        detail_url = response.meta['detail_url']
        category_url = response.meta['category_url']
        
        # Extract business name
        name = response.css('h1.business-name::text').get()
        name = name.strip() if name else ''
        
        # Extract phone
        phone = response.css('p.phone.label span.label::text').get()
        phone = phone.strip() if phone else ''
        
        # Extract website
        website = response.css('a.website-link::attr(href)').get()
        website = website.strip() if website else ''
        
        # Extract email
        email = response.css('p a.email-business::attr(href)').get()
        if email:
            email = email.replace('mailto:', '').strip()
        else:
            email = ''
        
        data = {
            'Detail_Url': detail_url,
            'Category_Url': category_url,
            'name': name,
            'phone': phone,
            'website': website,
            'email': email
        }
        
        # Save immediately to CSV
        self.save_to_csv(data)
        
        self.logger.info(f"✓ Scraped: {name}")
        
        yield data
    
    def save_to_csv(self, data):
        """Save data to CSV immediately"""
        with open(self.output_file, 'a', newline='', encoding='utf-8') as f:
            fieldnames = ['Detail_Url', 'Category_Url', 'name', 'phone', 'website', 'email']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writerow(data)
        self.logger.info(f"✓ Saved to {self.output_file}")


if __name__ == '__main__':
    # Run the spider
    process = CrawlerProcess()
    process.crawl(SuperpagesSpider)
    process.start()