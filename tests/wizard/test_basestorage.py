from django.test import TestCase

from formtools.wizard.storage.base import BaseStorage


class TestBaseStorage(TestCase):

    def test_subclass_can_override_get_current_step(self):
        class MyStorage(BaseStorage):
            def _get_current_step(self):
                return 'foo'

        self.assertEqual(MyStorage('/').current_step, 'foo')

    def test_subclass_can_override_get_extra_data(self):
        class MyStorage(BaseStorage):
            def _get_extra_data(self):
                return 'foo'

        self.assertEqual(MyStorage('/').extra_data, 'foo')

    def test_multiple_files_roundtrip_and_reset(self):
        import tempfile

        from django.core.files.storage import FileSystemStorage
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.http import HttpResponse
        from django.utils.datastructures import MultiValueDict

        with tempfile.TemporaryDirectory() as tmpdir:
            file_storage = FileSystemStorage(location=tmpdir)
            storage = BaseStorage('/', file_storage=file_storage)
            storage.init_data()

            file1 = SimpleUploadedFile('a.txt', b'alpha', content_type='text/plain')
            file2 = SimpleUploadedFile('b.txt', b'beta', content_type='text/plain')
            files = MultiValueDict({'attachments': [file1, file2]})

            storage.set_step_files('step1', files)
            retrieved = storage.get_step_files('step1')
            self.assertIsInstance(retrieved, MultiValueDict)
            retrieved_list = retrieved.getlist('attachments')
            self.assertEqual(len(retrieved_list), 2)
            self.assertEqual([f.name for f in retrieved_list], ['a.txt', 'b.txt'])
            self.assertEqual([f.read() for f in retrieved_list], [b'alpha', b'beta'])

            saved_tmp_names = [item['tmp_name'] for item in storage.data['step_files']['step1']['attachments']]
            storage.reset()
            self.assertEqual(storage._tmp_files, saved_tmp_names)
            storage.update_response(HttpResponse())
            for tmp_name in saved_tmp_names:
                self.assertFalse(file_storage.exists(tmp_name))
