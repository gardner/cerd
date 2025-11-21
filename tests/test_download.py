import unittest
import os
from pathlib import Path
from unittest.mock import patch, MagicMock
from download import extract_civil_society_links, get_document_info, download_file

class TestDownload(unittest.TestCase):
    def setUp(self):
        self.fixtures_dir = Path(__file__).parent / "fixtures"
        with open(self.fixtures_dir / "index.html", "r", encoding="utf-8") as f:
            self.index_html = f.read()
        with open(self.fixtures_dir / "doc_detail.html", "r", encoding="utf-8") as f:
            self.doc_detail_html = f.read()

    def test_extract_civil_society_links(self):
        """Test extracting links from the index page."""
        links = extract_civil_society_links(self.index_html)
        self.assertTrue(len(links) > 0, "Should find at least one link")

        # Check structure of returned items
        first_item = links[0]
        self.assertIsInstance(first_item, dict)
        self.assertIn('url', first_item)
        self.assertIn('country', first_item)

        # Check for a known link from the fixture
        # Example: /_layouts/15/TreatyBodyExternal/Download.aspx?symbolno=INT%2FCERD%2FNGO%2FBDI%2F66499&Lang=en
        # The fixture has Burundi (BDI)
        expected_part = "symbolno=INT%2FCERD%2FNGO%2FBDI%2F66499"
        found = False
        for item in links:
            if expected_part in item['url']:
                found = True
                self.assertEqual(item['country'], "Burundi")
                break
        self.assertTrue(found, f"Link with {expected_part} not found")

        # Ensure we don't extract links for other types (e.g. State party's report) unless they are also Civil Society?
        # The requirement is "Info from Civil Society Organizations".

    def test_get_document_info_preferences(self):
        """Test extracting document info with preferences (English PDF > English DOCX > Any PDF > Any DOCX)."""
        # The fixture has English DOCX. Let's modify it to test preferences if needed,
        # or just assert what's in the fixture.
        # Fixture has: English DOCX (imgDocx), but no PDF link visible in the snippet I saw?
        # Wait, looking at the fixture content:
        # <td align="center"><a id="..." title="English docx" href="...">...</a></td>
        # <td align="center"><a id="..." href="#"></a></td> (PDF link is empty/hash)

        # So for the current fixture, it should find English DOCX.
        info = get_document_info(self.doc_detail_html)
        self.assertEqual(info['type'], 'docx')
        self.assertIn("DownloadDraft.aspx?key=", info['url'])

        # Let's create a synthetic HTML to test priorities
        # Must include class="rgMasterTable" and headers for the logic to work
        html_priority = """
        <html><body><table class="rgMasterTable">
            <thead><tr><th>Language</th><th>doc</th><th>docx</th><th>pdf</th></tr></thead>
            <tbody>
            <tr><td>French</td><td></td><td></td><td><a href="fr.pdf" title="French pdf">pdf</a></td></tr>
            <tr><td>English</td><td></td><td><a href="en.docx" title="English docx">docx</a></td><td></td></tr>
            </tbody>
        </table></body></html>
        """
        # Should pick English DOCX over French PDF?
        # User said "Prefer English documents". So English DOCX > French PDF.
        info = get_document_info(html_priority)
        self.assertEqual(info['url'], 'en.docx')
        self.assertEqual(info['type'], 'docx')

        html_priority_2 = """
        <html><body><table class="rgMasterTable">
            <thead><tr><th>Language</th><th>doc</th><th>docx</th><th>pdf</th></tr></thead>
            <tbody>
            <tr><td>English</td><td></td><td><a href="en.docx" title="English docx">docx</a></td><td><a href="en.pdf" title="English pdf">pdf</a></td></tr>
            </tbody>
        </table></body></html>
        """
        # Should pick English PDF over English DOCX
        info = get_document_info(html_priority_2)
        self.assertEqual(info['url'], 'en.pdf')
        self.assertEqual(info['type'], 'pdf')

    @patch('download.session')
    def test_download_file(self, mock_session):
        """Test downloading a file."""
        # Mock the response
        mock_response = MagicMock()
        mock_response.content = b"fake content"
        mock_response.raise_for_status.return_value = None
        mock_session.get.return_value = mock_response

        test_url = "http://example.com/doc.docx"
        test_dest = Path("data/test_doc.docx")

        # Ensure data dir exists
        if not test_dest.parent.exists():
            test_dest.parent.mkdir(parents=True)

        try:
            download_file(test_url, test_dest)

            # Verify get was called on the global session
            mock_session.get.assert_called_with(test_url)

            self.assertTrue(test_dest.exists())
            with open(test_dest, "rb") as f:
                content = f.read()
            self.assertEqual(content, b"fake content")
        finally:
            if test_dest.exists():
                os.remove(test_dest)

    @patch('download.session')
    def test_main(self, mock_session):
        """Test the main function orchestration."""
        from download import main

        # Mock responses
        # 1. Seed page
        mock_seed_response = MagicMock()
        mock_seed_response.text = self.index_html
        mock_seed_response.raise_for_status.return_value = None

        # 2. Detail page
        mock_detail_response = MagicMock()
        mock_detail_response.text = self.doc_detail_html
        mock_detail_response.raise_for_status.return_value = None

        # 3. File download
        mock_file_response = MagicMock()
        mock_file_response.content = b"file content"
        mock_file_response.raise_for_status.return_value = None

        def side_effect(url, **kwargs):
            if "SessionDetails1.aspx" in url:
                return mock_seed_response
            elif "Download.aspx" in url:
                return mock_detail_response
            elif "DownloadDraft.aspx" in url:
                return mock_file_response
            return MagicMock()

        mock_session.get.side_effect = side_effect

        with patch('builtins.open', new_callable=MagicMock) as mock_open:
            main()

        self.assertTrue(mock_session.get.call_count >= 3)

if __name__ == '__main__':
    unittest.main()
