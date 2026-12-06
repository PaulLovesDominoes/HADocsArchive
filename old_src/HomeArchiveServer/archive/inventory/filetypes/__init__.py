# pylint: disable=W0603, C0103
import os
import os.path as path

import sys
import traceback

import json
import importlib
from datetime import datetime
import time
import archive.inventory

from utils import dir_utils, file_utils, json_utils

CONFIG_FILENAME = 'file-types.json'

PLUGINS_PACKAGE_BASE = 'archive.inventory.filetypes.analyzers.'

class FileTypeError(Exception):
    """Exception raised when there is a FileType error of some sort.

    Attributes:
        message -- explanation of the error
    """

    def __init__(self, message):
        super().__init__(message)
        self.message = message


all_filetypes = []     # List of all file types loaded from the file types config
exttypes = {}      # file extension : list of types
analyzers_cache = {}     # analyzer tool : loaded python module

module_type_mappings = {}  # _module_type : filetype  [to identify the type from file content]


def make_module_mapping(module_name_arg, mapping_arg):
    return module_name_arg + ":" + mapping_arg

def analyze(digitalfile_path):
    """ Analyze the file and return a JSONable representation of its technical metadata, 
    including file metadata such as last modified and created dates and 
    content-specific metadata such as image resolution and image size.
    """
    
    tech_md = {}

    # to do:  Compute the file MD5
    try:
        print("  Computing MD5: " + digitalfile_path)
        tech_md['signature'] = file_utils.md5file(digitalfile_path)
    except:  # (TODO:  Perhaps do something better here)
        pass

    print("  Computing metadata: " + digitalfile_path)
    tech_md.update(findtype_and_analyze(digitalfile_path))
    
    return tech_md

def check_signature(digitalfile_path, signature):
    print("  Computing MD5 for signature check: " + digitalfile_path)
    md5_sig = file_utils.md5file(digitalfile_path)
    if md5_sig != signature:
        print("ERROR:  Signature mismatch (%s != %s) for file %s" % (md5_sig, signature, digitalfile_path))
        return False
    else:
        return True

def findtype_and_analyze(digitalfile_path):
    """
    Analyze the contents of a single digital file
    Typically starts with the extension, then finds a list of file types with that extension,
    then tries analyzing the file to determine the exact file type (mime type) and to extract other
    technical metadata (such as height, width, resolution, frames per second, etc.) specific to the type

    First version:  Only handles TIFF and JPEG and analysis based on Python PIL Image Analysis
    """

    #
    # Use the file extension to determine analyzers, then analyze it
    # To Do:  In the future check for magic numbers and other indicators (Mac resources?) to determine type
    #         and/or apply sequence of typing methods
    #
    ext_normalized = path.splitext(digitalfile_path)[1][1:].lower()
    if not ext_normalized:
        return analysis_error('Missing extension, unable to determine file type')

    #
    # get the type object from the file-types config
    #
    if ext_normalized not in exttypes:
        return analysis_error('Extension %s has no type in %s' % (ext_normalized, CONFIG_FILENAME))
    types_list = exttypes[ext_normalized]

    #
    # Scan through all types associated with that extension
    #
    attempted_types = []
    errors_encountered = []

    for filetype in types_list:
        mime = filetype.get('mime')

        # Simply skip any types without a 'mime' field (probably these are placeholders for future inclusions?)
        if mime is None:
            continue

        attempted_types.append(mime)

        # Simply skip any types without analyzers (probably these are placeholders for future inclusions?)
        if 'analyzers' not in filetype:
            continue

        #
        # scan through all analyzers associated with that type
        # try and find one which can understand the file contents
        #
        for analyzer in filetype['analyzers']:
            module = analyzer.get('module')
            if module is None:
                add_analyzer_error(errors_encountered, mime, module,
                                   'Missing "module" parameter for file type in type configuration %s' % CONFIG_FILENAME)
                continue
                
            analyzer = check_and_load_analyzer_module(module, mime)
            if analyzer is None:
                add_analyzer_error(errors_encountered, mime, module,
                                   'Unable to load python module for analyzer (%s%s)' % (PLUGINS_PACKAGE_BASE, module))
                continue

            analysis_results = None
            try:
                analysis_results = analyzer.analyze(digitalfile_path)
            except Exception as e:
                #traceback.print_exc(file=sys.stdout)
                add_analyzer_error(errors_encountered, mime, module, 
                                   'Exception encountered applying analyzer (error = %s)' % e )
                continue

            if not analysis_results[0]:
                add_analyzer_error(errors_encountered, mime, module, analysis_results[1])
                continue

            #
            # Use the _module_type with the analyzer mappings to determine the mime time, as detected
            # based on the content of the file (as opposed to the file extension)
            #
            tech_md = analysis_results[1]
            moduletype = tech_md.get('_module_type')
            if moduletype is not None:
                identified_filetype = module_type_mappings[moduletype]
                if identified_filetype is not None:
                    identified_mime = identified_filetype.get('mime')
                    if identified_mime is not None:
                        mime = identified_mime
            
            tech_md['mime'] = mime
            return tech_md

    #
    # If we get here, then no analyzer was found that worked.
    # Write out an error to a log file of everything that was tried
    # > TODO:  Change to log file (or error logging mechanism) output
    #
    error_json = {
        'timestamp':datetime.utcfromtimestamp(time.time()).isoformat(),
        'digitalfile_path': digitalfile_path,
        'mime': mime,
        'attempted_types': attempted_types,
        'errors_encountered': errors_encountered
        }
        
    with open('analysis_errors.log', 'a') as error_fp:
        json.dump(error_json, error_fp, allow_nan=False, sort_keys=False, indent=2)

    return analysis_error('Unable to find a working analyzer for file %s' % digitalfile_path)


def add_analyzer_error(errors_encountered, mime, tool, message):
    analysis = {'msg': message}
    if mime is not None:
        analysis['mime'] = mime
    if tool is not None:
        analysis['tool'] = tool
    errors_encountered.append(analysis)


def check_and_load_analyzer_module(tool, mime):
    global analyzers_cache

    if tool in analyzers_cache:
        return analyzers_cache[tool]

    #
    # load the tool, TODO: use a more sophisticated path search
    #
    analyzer = None
    #analyzers_module = tool
    analyzers_module = PLUGINS_PACKAGE_BASE + tool
    try:
        analyzer = importlib.import_module(analyzers_module)
    except ImportError as e:
        # TO DO:  Log error to log file
        print('ERROR: Analyzer tool %s (from within the "%s" package) in type %s can not be dynamically loaded (error = %s).' % (analyzers_module, PLUGINS_PACKAGE_BASE, mime, str(e)))
        analyzer = None
        exit()

    analyzers_cache[tool] = analyzer
    return analyzer


def analysis_error(message):
    return {"mime":"unknown", "error":{"msg":message}}


################
##### MAIN #####
################

#
# To do:  specify home directory in environment variable?
#

FILETYPES_PATH = path.join(path.dirname(__file__), CONFIG_FILENAME)

def load_allfiletypes():
    loaded_filetypes = None
    print('Types File: ' + str(FILETYPES_PATH))
    with open(FILETYPES_PATH, 'r') as filetypes_fp:
        loaded_filetypes = json.load(filetypes_fp)

    #print 'TYPES JSON = ' + str(filetypes)
    print('%d File Types Loaded from %s' % (len(loaded_filetypes), FILETYPES_PATH))

    schema_results = json_utils.schema_check(
        [
            {
                "type":str,
                "mime":str,
                "extensions":[str],
                "analyzers":[
                    {
                        "module":str, 
                        "mappings":[str]
                    }
                ]
            }
        ],
        loaded_filetypes
    )

    if not schema_results[0]:
        raise FileTypeError("Schema error in file types configuration file (%s). Field = %s. Message = %s" %
                            (FILETYPES_PATH, schema_results[1], schema_results[2]))
    
    return loaded_filetypes

all_filetypes = load_allfiletypes()

#
# Create the cross reference mappings
#

def create_cross_reference_mappings():
    global exttypes, module_type_mappings, all_filetypes

    filetype_count = 0
    for filetype in all_filetypes:
        filetype_count += 1
        mime = filetype.get('mime')
        if mime is None:
            print('ERROR in file-types configuration, an entry  for file type number %d - missing "mime" field' % filetype_count)
            
        try:
            for ext in filetype['extensions']:
                extlist = exttypes.get(ext)
                if extlist is None:
                    extlist = []
                    exttypes[ext] = extlist

                extlist.append(filetype)
        except:
            print('ERROR in file-types configuration for file type %s, "extensions" field is not a list or otherwise formatted incorrectly' % mime)
        
        if 'analyzers' not in filetype:
            continue
            
        try:
            for analyzer in filetype['analyzers']:
                if 'mappings' not in analyzer:
                    continue
                    
                module_name = analyzer.get('module')
                for mapping in analyzer['mappings']:
                    module_mapping = make_module_mapping(module_name, mapping)
                    if module_mapping in module_type_mappings:
                        print('ERROR in file-types configuration for file type %s, "analyzers" field "mappings" sub-field are not unique, the same mappings value is found in multiple file types, which is not allowed' % mime)
                        continue
                    module_type_mappings[module_mapping] = filetype
        except Exception as e:
            print('ERROR in file-types configuration for file type %s, "analyzers" field is not a list or otherwise formatted incorrectly (error = %s)' % 
                  (mime, str(e)))

    #print 'EXTENSIONS XREF = ' + str(exttypes)
    print('%d File Extensions Mapped' % len(exttypes))
    print('%d Module Type Mappings' % len(module_type_mappings))


create_cross_reference_mappings()

