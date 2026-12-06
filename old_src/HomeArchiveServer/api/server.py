from os import path

from flask import Flask, url_for, send_from_directory, send_file, jsonify, request   # pylint: disable=W0611
from flask_cors import CORS
import werkzeug
import elasticsearch

import api
import operations


app = Flask(__name__)
CORS(app)

@app.route("/api/test")
def test():
    return jsonify({"status_msg":"ok","test":"completed"})

@app.route("/api/status")
def status():
    # Check, is update already running
    # If so, return current status & background process ID
    # Otherwise, start an update
    # Return background process ID
    status_data = api.MD_STORE.status()
    return jsonify(status_data)

@app.route("/api/item/<path:item_id>")
def item(item_id):
    print("**** API: FETCH ITEM ****", item_id)
    item_data = api.MD_STORE.item(item_id)
    return jsonify(item_data)

@app.route('/api/operations/fetch/<path:item_id>')  ## Is this needed anymore?
def operation_fetch(item_id):
    api.check_id(item_id)
    ops = api.MD_STORE.operations(item_id)
    return jsonify(ops)

@app.route('/api/operations/undo', methods = ['POST'])
def operation_set_bulk():
    undo_data = request.get_json()
    ops = operations.undo(undo_data)
    return jsonify(ops)

@app.route('/api/operations/execute', methods = ['POST']) 
def operation_execute():
    op_data = request.get_json()
    res = operations.execute_compound_op(op_data)
    return jsonify(res)

#
# FOR LATER:  WHEN PYTHON IS SERVING UP THE UI AS WELL
#

@app.errorhandler(werkzeug.exceptions.NotFound)
def handle_not_found(e):
    return 'Not Found or Improper Request:  ' + str(e), 404

@app.errorhandler(werkzeug.exceptions.BadRequest)
def handle_bad_request(e):
    return 'Not Found or Improper Request:  ' + str(e), 400

@app.errorhandler(ValueError)
@app.errorhandler(KeyError)
def handle_bad_value(e):
    return 'Improper value used for api call:  ' + str(e), 400

@app.errorhandler(elasticsearch.exceptions.RequestError)
@app.errorhandler(elasticsearch.exceptions.NotFoundError)
def handle_es_not_found(e):
    return str(e), e.status_code

# or, without the decorator
app.register_error_handler(400, handle_bad_request)

@app.route('/file/<path:item_data_to_fetch>')
def send_archive_file(item_data_to_fetch):
    parts = item_data_to_fetch.split('/')
    if len(parts) <= 1:
        return 'Improper ID to fetch a file:  ' + item_data_to_fetch, 400

    # Get the version, if it exists
    part_to_get = 0
    version = api.LATEST_VERSION
    try:
        version = int(parts[part_to_get-1])
        part_to_get -= 1
    except:
        pass # do nothing if it fails

    if version < 0 and version != api.LATEST_VERSION:
        return 'Improper ID to fetch a file:  ' + item_data_to_fetch, 400
    if version > 5000:
        return 'Improper ID to fetch a file:  ' + item_data_to_fetch, 400

    # Get the size, if it exists
    size = "sm"
    if parts[part_to_get-1] in api.SIZES:
        size = parts[part_to_get-1]
        part_to_get -= 1

    # what's left is the item ID
    if part_to_get == 0:
        item_id = item_data_to_fetch
    else:
        item_id = "/".join(parts[0:part_to_get])

    # Double check everything else is OK
    api.check_size(size)
    api.check_id(item_id)

    # rebuild() only rebuilds when it has to, otherwise it returns the file path
    file_to_return = operations.rebuild(item_id, size, version=version)
    print("API:  FETCH FILE", size, item_id, file_to_return)

    return send_file( file_to_return )

@app.route("/")
def send_home():
    print("*** HOME ***")
    return send_file("C:\\dev\\HomeArchiveUI\\dist\\HomeArchive\\index.html")

@app.route("/<path:filepath>")
def send_ui_file(filepath):
    print("*** PATH ***", filepath)
    return send_file(path.join("C:\\dev\\HomeArchiveUI\\dist\\HomeArchive\\", filepath))


def run():
#    app.debug = True
     app.run(host = '0.0.0.0',port=5000)
#     app.run(port=5000)
