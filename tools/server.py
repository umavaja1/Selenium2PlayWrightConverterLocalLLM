from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import os
import sys

# Add parent directory to path to import converter
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.converter import process_conversion

class ConverterHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.path = '/tools/ui/index.html'
        return SimpleHTTPRequestHandler.do_GET(self)

    def do_POST(self):
        if self.path == '/api/convert':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data)
                source_code = data.get('sourceCode', '')
                out_dir = data.get('outputDirectory', './output')
                filename = data.get('outputFilename', 'converted.spec.ts')
                
                converted_code, full_path = process_conversion(source_code, out_dir, filename)
                
                response = {
                    "status": "success",
                    "convertedCode": converted_code,
                    "filePath": full_path,
                    "message": "Conversion successful"
                }
            except Exception as e:
                response = {
                    "status": "error",
                    "message": str(e),
                    "convertedCode": ""
                }
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            self.send_error(404)

def run(server_class=HTTPServer, handler_class=ConverterHandler, port=8000):
    server_address = ('', port)
    print(f"🚀 Converter UI running at http://localhost:{port}")
    httpd = server_class(server_address, handler_class)
    httpd.serve_forever()

if __name__ == '__main__':
    run()
