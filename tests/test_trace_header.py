from aws_xray_sdk.core.models.trace_header import TraceHeader


TRACE_ID = '1-5759e988-bd862e3fe1be46a994272793'
PARENT_ID = '53995c3f42cd8ad8'


def test_no_sample():
    header = TraceHeader(root=TRACE_ID, parent=PARENT_ID)
    assert header.sampled is None
    assert header.root == TRACE_ID
    assert header.parent == PARENT_ID
    assert header.to_header_str() == 'Root=%s;Parent=%s' % (TRACE_ID, PARENT_ID)


def test_no_parent():
    header = TraceHeader(root=TRACE_ID, sampled=1)
    assert header.parent is None
    assert header.to_header_str() == 'Root=%s;Sampled=1' % TRACE_ID


def test_from_str():
    # a full header string that has all fields present
    header_str1 = 'Root=%s;Parent=%s;Sampled=1' % (TRACE_ID, PARENT_ID)
    header1 = TraceHeader.from_header_str(header_str1)
    assert header1.root == TRACE_ID
    assert header1.parent == PARENT_ID
    assert header1.sampled == 1

    # missing parent id
    header_str2 = 'Root=%s;Sampled=?' % TRACE_ID
    header2 = TraceHeader.from_header_str(header_str2)
    assert header2.root == TRACE_ID
    assert header2.parent is None
    assert header2.sampled == '?'

    # missing sampled
    header_str3 = 'Root=%s;Parent=%s' % (TRACE_ID, PARENT_ID)
    header3 = TraceHeader.from_header_str(header_str3)
    assert header3.root == TRACE_ID
    assert header3.parent == PARENT_ID
    assert header3.sampled is None


def test_arbitrary_fields():
    origin_header_str = 'Root=%s;k1=v1;k2=v2' % TRACE_ID
    header = TraceHeader.from_header_str(origin_header_str)
    header_str = header.to_header_str()

    assert 'k1=v1' in header_str
    assert 'k2=v2' in header_str


def test_invalid_str():
    header = TraceHeader.from_header_str('some invalid string')
    assert header.root is None
    assert header.parent is None
    assert header.sampled is None


def test_from_str_with_space_after_delimiter():
    header = TraceHeader.from_header_str(
        'Root=%s; Parent=%s; Sampled=1' % (TRACE_ID, PARENT_ID))
    assert header.root == TRACE_ID
    assert header.parent == PARENT_ID
    assert header.sampled == 1
    assert header.data == {}


def test_from_str_with_trailing_delimiter():
    header = TraceHeader.from_header_str(
        'Root=%s;Sampled=1;' % TRACE_ID)
    assert header.root == TRACE_ID
    assert header.sampled == 1


def test_arbitrary_field_value_with_equals():
    header = TraceHeader.from_header_str(
        'Root=%s;Token=abc==' % TRACE_ID)
    assert header.root == TRACE_ID
    assert header.data == {'Token': 'abc=='}
    assert 'Token=abc==' in header.to_header_str()


def test_from_str_with_empty_segment():
    header = TraceHeader.from_header_str(
        'Root=%s;;Sampled=1' % TRACE_ID)
    assert header.root == TRACE_ID
    assert header.sampled == 1
    assert header.data == {}


def test_from_str_with_whitespace_around_equals():
    header = TraceHeader.from_header_str(
        'Root=%s; Sampled = 1' % TRACE_ID)
    assert header.root == TRACE_ID
    assert header.sampled == 1
    assert header.data == {}


def test_arbitrary_field_value_with_multiple_equals():
    header = TraceHeader.from_header_str(
        'Root=%s;Token=a=b=c' % TRACE_ID)
    assert header.root == TRACE_ID
    assert header.data == {'Token': 'a=b=c'}
    assert 'Token=a=b=c' in header.to_header_str()


def test_self_field_ignored():
    header = TraceHeader.from_header_str(
        'Root=%s;Self=%s;Sampled=1' % (TRACE_ID, PARENT_ID))
    assert header.root == TRACE_ID
    assert header.sampled == 1
    assert header.data == {}
    header = TraceHeader.from_header_str(
        'Root=%s; Self=%s;Sampled=1' % (TRACE_ID, PARENT_ID))
    assert header.root == TRACE_ID
    assert header.sampled == 1
    assert header.data == {}


def test_empty_key_rejected():
    header = TraceHeader.from_header_str(
        'Root=%s;=something' % TRACE_ID)
    assert header.root is None
    assert header.parent is None
    assert header.sampled is None
    assert header.data is None
    header = TraceHeader.from_header_str(
        'Root=%s; =something' % TRACE_ID)
    assert header.root is None
    assert header.parent is None
    assert header.sampled is None
    assert header.data is None


def test_empty_values_preserved():
    header = TraceHeader.from_header_str('Root=;Sampled=')
    assert header.root == ''
    assert header.sampled is None
    assert header.data == {}
    header = TraceHeader.from_header_str(
        'Root=%s;Token=' % TRACE_ID)
    assert header.root == TRACE_ID
    assert header.data == {'Token': ''}
