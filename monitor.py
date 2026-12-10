import os
import sys
import oci
import requests

def main():
    config = dict(user=os.environ['OCI_USER'], tenancy=os.environ['OCI_TENANCY'], fingerprint=os.environ['OCI_FINGERPRINT'], key_content=os.environ['OCI_PRIVATE_KEY'], region='ap-mumbai-1')
    oci.config.validate_config(config)
    identity = oci.identity.IdentityClient(config, timeout=(10,30))
    compute = oci.core.ComputeClient(config, timeout=(10,30))
    models = oci.core.models
    domains = identity.list_availability_domains(config['tenancy']).data
    if not domains:
        raise RuntimeError('No availability domains returned')
    available = []
    for domain in domains:
        report = compute.create_compute_capacity_report(models.CreateComputeCapacityReportDetails(compartment_id=config['tenancy'], availability_domain=domain.name, shape_availabilities=[models.CreateCapacityReportShapeAvailabilityDetails(instance_shape='VM.Standard.A1.Flex', instance_shape_config=models.CapacityReportInstanceShapeConfig(ocpus=2, memory_in_gbs=12))])).data
        if not report.shape_availabilities:
            raise RuntimeError('Empty capacity report')
        for item in report.shape_availabilities:
            print('Capacity status:', item.availability_status)
            if item.availability_status == 'AVAILABLE' and (item.available_count is None or item.available_count > 0):
                available.append(f'{domain.name} / {item.fault_domain or "Automatic"}')
            elif item.availability_status not in ('AVAILABLE', 'OUT_OF_HOST_CAPACITY', 'HARDWARE_NOT_SUPPORTED'):
                raise RuntimeError('Unrecognized capacity status')
    if available:
        message = '🚨 OCI capacity reported available\nMumbai | A1 Flex | 2 OCPUs | 12 GB\n' + '\n'.join(available) + '\nCreate your VM promptly: https://cloud.oracle.com/compute/instances\nCapacity is not reserved; quota and launch success are not guaranteed.'
        response = requests.post('https://api.telegram.org/bot' + os.environ['TELEGRAM_BOT_TOKEN'] + '/sendMessage', json={'chat_id': os.environ['TELEGRAM_CHAT_ID'], 'text': message}, timeout=20)
        if response.status_code != 200 or not response.json().get('ok'):
            raise RuntimeError('Telegram delivery failed')
        with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
            output.write('alerted=true\n')
        print('Telegram alert sent.')
    else:
        print('No available capacity reported.')

if __name__ == '__main__':
    try:
        main()
    except oci.exceptions.ServiceError as exc:
        print(f'OCI API failure: HTTP {exc.status}; code {exc.code}', file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f'Monitor failed: {type(exc).__name__}', file=sys.stderr)
        sys.exit(1)
