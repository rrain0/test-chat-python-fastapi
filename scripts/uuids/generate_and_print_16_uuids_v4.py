from uuid import uuid4


def generate_and_print_16_uuids_v4():
    for _ in range(16):
        print(uuid4())


generate_and_print_16_uuids_v4()
