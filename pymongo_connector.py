"""
Lightweight file-backed collections that mimic the minimal pymongo Collection
API used by this project. This lets the app run without MongoDB.

Supported methods: count_documents(filter), insert_one(doc), find(filter=None),
update_one(filter, update), delete_one(filter).

Data is persisted in `data.json` next to this file.
"""
import json
import os
from copy import deepcopy

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data.json')


def _load_data():
	if not os.path.exists(DATA_FILE):
		return {'Book': [], 'Publisher': [], 'Student': [], 'Librarian': [], 'User': [], 'Issue': []}
	with open(DATA_FILE, 'r', encoding='utf-8') as f:
		try:
			return json.load(f)
		except Exception:
			return {'Book': [], 'Publisher': [], 'Student': [], 'Librarian': [], 'User': [], 'Issue': []}


def _save_data(data):
	with open(DATA_FILE, 'w', encoding='utf-8') as f:
		json.dump(data, f, indent=2)


def _match_field(doc_val, condition):
	if isinstance(condition, dict):
		for op, target in condition.items():
			if op == '$gte':
				if doc_val is None or not (doc_val >= target):
					return False
			elif op == '$gt':
				if doc_val is None or not (doc_val > target):
					return False
			elif op == '$lte':
				if doc_val is None or not (doc_val <= target):
					return False
			elif op == '$lt':
				if doc_val is None or not (doc_val < target):
					return False
			elif op == '$ne':
				if doc_val == target:
					return False
			elif op == '$in':
				if doc_val not in target:
					return False
			elif op == '$nin':
				if doc_val in target:
					return False
		return True
	else:
		return doc_val == condition


def _match_doc(doc, filter_dict):
	if not filter_dict:
		return True
	for key, value in filter_dict.items():
		if key == '$and':
			if not isinstance(value, list) or not all(_match_doc(doc, sub) for sub in value):
				return False
		elif key == '$or':
			if not isinstance(value, list) or not any(_match_doc(doc, sub) for sub in value):
				return False
		else:
			if not _match_field(doc.get(key), value):
				return False
	return True


class FileCollection:
	def __init__(self, name):
		self.name = name

	def _read(self):
		data = _load_data()
		return data.get(self.name, [])

	def _write(self, items):
		data = _load_data()
		data[self.name] = items
		_save_data(data)

	def count_documents(self, filter):
		items = self._read()
		return sum(1 for d in items if _match_doc(d, filter))

	def insert_one(self, doc):
		items = self._read()
		items.append(deepcopy(doc))
		self._write(items)
		return {'acknowledged': True}

	def find(self, filter=None):
		items = self._read()
		for d in items:
			if _match_doc(d, filter):
				yield deepcopy(d)

	def update_one(self, filter, update):
		items = self._read()
		for i, doc in enumerate(items):
			if not _match_doc(doc, filter):
				continue

			# apply $set only
			setvals = update.get('$set', {})
			for k, v in setvals.items():
				doc[k] = v
			items[i] = doc
			self._write(items)
			return {'matched_count': 1, 'modified_count': 1}
		return {'matched_count': 0, 'modified_count': 0}

	def delete_one(self, filter):
		items = self._read()
		for i, doc in enumerate(items):
			if _match_doc(doc, filter):
				items.pop(i)
				self._write(items)
				return {'deleted_count': 1}
		return {'deleted_count': 0}


# Expose collections for compatibility
collection_book = FileCollection('Book')
collection_publisher = FileCollection('Publisher')
collection_student = FileCollection('Student')
collection_librarian = FileCollection('Librarian')
collection_user = FileCollection('User')
collection_issue = FileCollection('Issue')

