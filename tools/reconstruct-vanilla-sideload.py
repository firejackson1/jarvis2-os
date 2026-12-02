#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Reconstruct the exact vanilla developer candidate from its unsigned payload.

Run: python3 reconstruct-vanilla.py /path/to/delta_generator unsigned.bin output.zip
Use the pinned Android host delta_generator and its normal library environment.
Allow 1.3 GB of temporary space on the destination filesystem.
"""
import argparse
import base64
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('generator', 'unsigned', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if digest(args.unsigned) != 'de203b414dfc3041003efc3154b0ea2c90f9522e358d59b881496821b9a1f582':
        parser.error('unsigned payload differs from the verified candidate')
    with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
        work = Path(temp)
        for name in ('metadata.sig', 'payload.sig'):
            (work/name).write_bytes(base64.b64decode(PUBLIC_DATA[name], validate=True))
        signed = work/'signed.bin'
        subprocess.run([args.generator.resolve(), f'--in_file={args.unsigned}',
                        '--signature_size=512', f'--metadata_signature_file={work/"metadata.sig"}',
                        f'--payload_signature_file={work/"payload.sig"}', f'--out_file={signed}'], check=True)
        result = work/'candidate.zip'
        with result.open('xb') as dest, signed.open('rb') as source:
            dest.write(base64.b64decode(PUBLIC_DATA['zip-prefix.bin'], validate=True))
            shutil.copyfileobj(source, dest)
            dest.write(base64.b64decode(PUBLIC_DATA['zip-suffix.bin'], validate=True))
        if digest(result) != '5060d8b8338c3e1ec53f97837ed20e8a8bb84b2c5bbeb7fe2cdb36d326b26d3d':
            raise ValueError('reconstructed ZIP digest mismatch')
        os.link(result, args.output)

PUBLIC_DATA = {
    'metadata.sig': (
        'YKRueIA5nI6e31EkunEG9cHq2en0qTu/UJDOHOF89NOqN5mmrcvXreM9RG5wX7toKkZ/jshuX/IURJtRr10Mfu17'
        'vnX9VYEMeojAPMYckgtydPlp444/dA82ELE31WpFtqlpZAntN7Bv1qQAFSOsAX0kenOhMkODTCpq3RJktCFIqw31'
        '5J9jBUgxlYOQy82TG4V36jFS0/yP7mXMabuC+5PQIDVVArlkQNcuFTOgEndd3MqZv30Nn/HRAbY/9R3GGfFwltwB'
        'TaLsCaVOUrgn7I3Fo/R8pNxeRNEXM7HcyrBVj674YpbEQ9PyQbb5MM9BDI3+Jwo9J80woN9ik/JBUAcccDzIHM0E'
        'WQiatGbR73xDgccvi6h6BNMWHMb0SKjWwcqQBgEOJDIK5VqkVzH/82rQVjnPqMiE47YzwY2Rv6PUOGTtEwtvDUX0'
        'GhOBgdQdXciwat51mCKYtZuUBrtxXW5KREVKxAWzk3rVvxkiI1H7FsdCXtxKJtPgsewMbcqrsGAIuc6p1ZTt2Fdg'
        'eFvthx1GEoe5AH2fIQPa7/utwmVrUPJKjiBrxbiFezyt6STTPdS0qhY9lgn9okpbZyyp1WVJwERHBa+/7VxD6jGv'
        'hMtHo+vi+nKjiexoMwVpsk6D8kpsLp8NUolrvn77sUpZ22KXRHPnS2CEuEL0iczDEL4='
    ),
    'payload.sig': (
        'EKYHL/DNEgyp6N3/iaKoM+cfgS4xTyl9HqA0xzVlD358g36zPfC7jGi+r+KiKhsEeCO/DEAO9SOkvAParhIpsFh2'
        '9jq24nQWBhk3AO2bdOQDfS0oS8JGyoT9qthU44hI2GLAFT6Jhtk1YapZkZjJR6Ip3tkNSc6vFnq/EKi2MWAdaqaw'
        'o+XFObs9zMFtWDnq2AWYvJLSwEIdtkvtVBf+9W7z6jUpu7h7PGecaiUsvtMzRXaVokork2rCfHg5CFpe76bbPN8g'
        '5zqLdGHCZ5qYxNbVqn8/aax0N03T0I9OtRk5c8VGzozjas+r/SNBlYmKU7N5KGBZSUWwxEjmU/zkBVy9NX314plt'
        'kSQtkTaiNlKgv1kjtmlVERFKrmi0+13MU25T/BLEA6dFEQodXh4p+V6YYsMekM3WMJ9YekSuis80AFHIjrINQVKx'
        '4cWVBcgs3aSRKhsZeFqPUO0tqyDPTECxy1f6LzYkgpIf7V3ucXyb02HsHWM0PUqBB3N/rF3Dceh7vHXTc7MgfGCB'
        'nER5abCjpL2h8DEUNnbZfrBFZrK6ulXI7eKrh1mww95mREiDR+yxz5mKdMGfRH4Ynr+i0LwCgdnKjuOrbdSLQXfA'
        'HSKaD1OA06K5jV4E5vxXUNgzrtCt1Q5Y5HoceyOEX0+rhih4qEsegsn9t5cbL67kIac='
    ),
    'zip-prefix.bin': (
        'UEsDBAoAAAgAAAAAITooQ+1fEgEAABIBAAAdAAoATUVUQS1JTkYvY29tL2FuZHJvaWQvbWV0YWRhdGH+ygAANdkC'
        'AAAAb3RhLXJlcXVpcmVkLWNhY2hlPTAKb3RhLXR5cGU9QUIKcG9zdC1idWlsZD1vbm4vbGluZWFnZV9qYXJ2aXMy'
        'L2phcnZpczI6MTQvQVAyQS4yNDA5MDUuMDAzL2phcnZpczIuMTQ4YTYzZGZlOTg5OnVzZXIvcmVsZWFzZS1rZXlz'
        'CnBvc3QtYnVpbGQtaW5jcmVtZW50YWw9amFydmlzMi4xNDhhNjNkZmU5ODkKcG9zdC1zZGstbGV2ZWw9MzQKcG9z'
        'dC1zZWN1cml0eS1wYXRjaC1sZXZlbD0yMDI2LTExLTAxCnBvc3QtdGltZXN0YW1wPTE3OTU2MDExMjgKcHJlLWRl'
        'dmljZT1qYXJ2aXMyClBLAwQKAAAIAAAAACE6eqma/pwAAACcAAAAIAAGAE1FVEEtSU5GL2NvbS9hbmRyb2lkL21l'
        'dGFkYXRhLnBiNdkCAAAACAEqCQoHamFydmlzMjKMAQoHamFydmlzMhJVb25uL2xpbmVhZ2VfamFydmlzMi9qYXJ2'
        'aXMyOjE0L0FQMkEuMjQwOTA1LjAwMy9qYXJ2aXMyLjE0OGE2M2RmZTk4OTp1c2VyL3JlbGVhc2Uta2V5cxoUamFy'
        'dmlzMi4xNDhhNjNkZmU5ODkg6OWa2AYqAjM0MgoyMDI2LTExLTAxUEsDBAoAAAgAAAAAITqiPGtH14lVJdeJVSUL'
        'AAYAcGF5bG9hZC5iaW412QIAAAA='
    ),
    'zip-suffix.bin': (
        'UEsDBAoAAAgAAAAAITrFqy87mgAAAJoAAAAWAAYAcGF5bG9hZF9wcm9wZXJ0aWVzLnR4dDXZAgAAAEZJTEVfSEFT'
        'SD0xandWczlaTEpHbW5IRW9kQlVPWHNPQUdLVnZuR3o4UzdQcHY1VXMrazNZPQpGSUxFX1NJWkU9NjI2MzYyODM5'
        'Ck1FVEFEQVRBX0hBU0g9VlgxZWZFVnJxL29ULzdkaEtRcGs2eXVubi9acHgzTElYR2RtVWdaT0Nrdz0KTUVUQURB'
        'VEFfU0laRT0zODcwOQpQSwMEFAAICAgAAAAhOgAAAAAAAAAAAAAAABwAAABNRVRBLUlORi9jb20vYW5kcm9pZC9v'
        'dGFjZXJ0ZVU5E7NIDs35FZu7prgNBBM0NI0bc5jbkAHmBmOwzfXr199sslWjKiXSC56kenp//fULWdWw9R9FdX2M'
        'sAJ89U/xL8LEGEW+ogBKq8CKZVDhANyvsY1yxWxjeD5d628DLZuc2GjEK3Ri/TomuF5yCziqQcgOWO1DbU1F1QAd'
        'qGBdU29A+2PoD7ORw2yQhmTo2zRCb4z0PtPCOmeCDUHgyZUVEjIYTYV61THzOTKGq3wNNaYC7tDHjOmruwXBLyvK'
        'CscYHni1fGe1oLqZEFM2dGgiaoFgeuaKnRiGjgOh/LrGd51J7+aOUfjNmGRII+sVR2sVDOE7idCR+GpgyvgfxoRS'
        'rcaPcpuy1pI1shlHeK0q3Ji/pSjepHk4Y6GjysAJAOCwAlfwp38F42+RjlIR8nc5BC7/+vGs9ux1sS5nnb7r592i'
        'ZaeKlk++U6T34CN4G8SDaTvsRns63Zjydh2kwCX6ZBhQM1fd1XW3YbzwquIrzOq89GxSPO3eaNtwdoy6ZJ6hu7N1'
        'usy6Sub1gfSZqRKBeBgvMmu9WBUznN8ZXtTvKR92V4u70evpyjQDHLvn7xYjJ+oPrr+c39qUDUESmbZOeZA480M/'
        'jlLxfB7LXoSC2Ofo81oHXSfhF27qe0ksaRjeNdOw9E1AyO5r8+Ya5g11mLI64tXqAYd3YREXho9zugjCyB685bEc'
        'vNBnSvLNQgp/fMM98RmyC2D7d+ccC5nqz5iPP4QzulNhjGXZl6rt8rfDNSaBdFfrXjfH4wgSP+7mpQ0rI4xK+CHV'
        'pB6A1ExU9/5qncUShmWym62tEWR4NfTMO8KOa1TL/B3fH1QWLPm9ve4tshPHNr8akxkWsjSTOcbHTFXsQoxdJGwu'
        '+rQCerzZitffXRuR132HICQ5pTO5SLpU10xWKr298FIIcGGa9+iWxFtM0Q5xK7uz44H8eFnMgC2F6TzDuZicFWk3'
        'Us/YB/ndE02jnHg3t3Nn8Km3np/RmOYXIJd4I9inLdP01VGo9NAzylaDN2W0embUDZXPGq1LJ3cyZLiUZTxdbgGg'
        'T2OiZ6FiH6mfzBxR69WmkydDB/H1AG3CU2e65nHOcOxgasVnZtLZUTyjcTAEDpBH2lwDHzz+KPHicCqBKicYM1Zx'
        'a1nz973rxZnUjG+w74e3ZeN6WX8ic6lWlqsVjeBfWOL/wfB/YB84F1IGwU82qkwewJKrbqq7RpNW6ieqNwLAVkCl'
        'glo9lURzPhYndL+L2YEAUcjmTLtMb0d/XXs45fNJfPZ8HVvwW3x2XS0ujlWeqeIONd9erKdE2OH+m17y+uBC+vRb'
        'udHs3j6gOAgnzzx7D6AGRtPMjVbPYz1w7+KV0JVQTBupn8SPPRCO5CYsZ700Bm3+fbtONxtbW+ZWaKIb/SIV4yOf'
        'JqapTVl1jFNQvYv+wqEymT6X00eDxDMuIAtxYm+v6iDbGiElHrsOkl3iKg3dqTeKB+gZM4IzD+94AqB6XSJheAdK'
        't1vcmaiXYSedbRxNQTQEH6TGOdWqVbZdMVV4k5VNqnGNR1S3cB1OopHYH0Tqx33QLd8yTi4x3jfq1SrDBQ8wFZUF'
        'N5KxHfMnk++OCC9UqLcKZT2vVEQxboKK7Ph8hvno9/Rg6UerEBb6vdYJ5M9c4oX0+apWhtOklM3sXJHplFHzNMsK'
        'pHRWU0zvDzNs4sGZb8HWA9sYtYJIGJh7ElM0d7Eaqpor8RpTE69r8KXiJ3XKNsuPaUBGyYDi3Ln3gihP7I1XeQ5E'
        'Fnsm2NqVPUqVF7XgsLixTClO9L60jRC+lqfljkmO2Pm8XZdWKopAkubFzgdwFgv35FVzS/jKu+vxVtXrwyoRrD1Y'
        'zrB82pPMjOTkwqv9XBU2ZUaKi79PWhl6kqY8yl+p+qqGXUf8HofPsucv0k9TEWpsQTbfSjKEvDyRb9xMoNhKQYn/'
        'Jv6xUtWC/7bX/wJQSwcI7MduALEFAAB7BwAAUEsBAgoDCgAACAAAAAAhOihD7V8SAQAAEgEAAB0ACgAAAAAAAAAA'
        'AIABAAAAAE1FVEEtSU5GL2NvbS9hbmRyb2lkL21ldGFkYXRh/soAADXZAgAAAFBLAQIKAwoAAAgAAAAAITp6qZr+'
        'nAAAAJwAAAAgAAYAAAAAAAAAAACAAVcBAABNRVRBLUlORi9jb20vYW5kcm9pZC9tZXRhZGF0YS5wYjXZAgAAAFBL'
        'AQIKAwoAAAgAAAAAITqiPGtH14lVJdeJVSULAAYAAAAAAAAAAACAATcCAABwYXlsb2FkLmJpbjXZAgAAAFBLAQIK'
        'AwoAAAgAAAAAITrFqy87mgAAAJoAAAAWAAYAAAAAAAAAAACAAT2MVSVwYXlsb2FkX3Byb3BlcnRpZXMudHh0NdkC'
        'AAAAUEsBAhQAFAAICAgAAAAhOuzHbgCxBQAAewcAABwAAAAAAAAAAAAAAAAAEY1VJU1FVEEtSU5GL2NvbS9hbmRy'
        'b2lkL290YWNlcnRQSwUGAAAAAAUABQB8AQAADJNVJTMIc2lnbmVkIGJ5IFNpZ25BcGsAMIIIFwYJKoZIhvcNAQcC'
        'oIIICDCCCAQCAQExDzANBglghkgBZQMEAgEFADALBgkqhkiG9w0BBwGgggVdMIIFWTCCA0GgAwIBAgIUAXKYOFcC'
        'MjYD6+KhuiDNO/q3WoIwDQYJKoZIhvcNAQELBQAwOzEjMCEGA1UEAwwaSmFydmlzMiBVbm9mZmljaWFsIFJlbGVh'
        'c2UxFDASBgNVBAoMC0phY2tzb24gTGFiMCAXDTI2MTEyNDAyNDg0NVoYDzIwNTQwNDExMDI0ODQ1WjA7MSMwIQYD'
        'VQQDDBpKYXJ2aXMyIFVub2ZmaWNpYWwgUmVsZWFzZTEUMBIGA1UECgwLSmFja3NvbiBMYWIwggIiMA0GCSqGSIb3'
        'DQEBAQUAA4ICDwAwggIKAoICAQCgBuvz74cuTYrEl3KvNH6J1XJ6yN1BQgWvtcy0/Sd5WDPm8z2jkIRWyaqP2fPK'
        'm9URlZmmFirgkKRRxmoH5ECTC2wQpJbqCSGXiGxm6QLhf2nVRy3havrJE/chzFJr2gZ7dLp/bjSYE8bIcX258JXa'
        '5VkKN4P1w+K2imDoknbm9o48Jd4lH6sGqbmUZWMOJ0SD65mloo9ennzvyeV78lcFtpwmJJ/DuDxEsvZN9mmsh2i3'
        '1P7FFOlhMPRLMPFkI0NkpjJU4Iy7v8v25Yc1eUVWOmSvdvz57lbCZubV0ItTLR+5bFOeAOTXQ6Y7bETrI5YtQoRq'
        'eLofflfEOR5PzRLq7/RwNXhizdzUZTYkrvjVgLVWfDt/EZhmA9iq0ksuGkN3LNM3xOGwWD25EVSMXFIQRLgvruos'
        'tFfe3/uPpXjFOZQOMuG2bLNFNGM2zodr0g3vokW7xRFtj7Fds3g5JskjW/KyyDAV/4CkM4W9HgKbBCgJjH59VAIe'
        'MMXWPZYxY01QPfk6QSAczpN2mINC2kSLQHM4NWGP/Jb3d/uyZGG0QYyMx6kL5aSw6nWoacHABfIx3nOB11KQC0az'
        'Jb0OEUs0LjJbLhi0crG1J9+RqLBDvffYqHPUA1+oZJbVCOzaTZr4hJgxJ/+LJAYKzAjZ5061h5Ic243mMGetr2ar'
        'QCSLiQIDAQABo1MwUTAdBgNVHQ4EFgQUob3CRhBGTyykl8r/GLuUyyzSxbowHwYDVR0jBBgwFoAUob3CRhBGTyyk'
        'l8r/GLuUyyzSxbowDwYDVR0TAQH/BAUwAwEB/zANBgkqhkiG9w0BAQsFAAOCAgEAhE+fi6zvQVRuvMkAUF0FO4MO'
        'faPzlKwlDqcr+8nl5hYNDuetyJEeHQNf60eXDGTOvNn9OVyAYK9SlUH/T1sCP13yjdD8m7+SM6SdAEULiiriGhro'
        'hm4sepZ1g7eqx/J+8tOmQ9RZ34NpG2FxTXxKqPOINxbRgFq1iJH9eodcqq2ihMBEQL+UgselH4FfZqtH+tGDnYeD'
        '3DIZOxpgz/jhFFCYokkD/kZRCi1kEP05AFnY27QrmsYqAAgpHW7msUCkyN46hvmy/QxooM78L7TAaL6aGgwBOR8a'
        'C5M3BM0iRLdWhjDwm+8LZOtF/JzXmJNTNL+RoXx0pjCmHImDa8CvIi9LxzrtbBXQ8DH0VJjC0NnK0W02RZFebztt'
        'mrzlyaz31djCNFDQ1qAcnc957anpgw24G9a3bOcCB1a2EcabbeFCkNieqst2mx8z4Ms7OJUOLoGeZ2DcS92eiX8g'
        'mgh4fIwY0q5JGDpEIn0+bxNTY1A/WZmFYcQXl78Bq3P5E54AWN363hRBS0EBvEe4I8x32f8q1yvji7VpvnNRoZcF'
        '3r6xKvj9eeU99rvOcmA68eR+SgrjTCsklIxghwdNfFDhSDfrDfnOqB2o/qRDKOnwC3a2o04Yun1Cml/10S0Tw0hK'
        'EVkkruoT336uFJ+qeVG3e/iug9L7cf+/sIiqAexf7CYxggJ+MIICegIBATBTMDsxIzAhBgNVBAMMGkphcnZpczIg'
        'VW5vZmZpY2lhbCBSZWxlYXNlMRQwEgYDVQQKDAtKYWNrc29uIExhYgIUAXKYOFcCMjYD6+KhuiDNO/q3WoIwDQYJ'
        'YIZIAWUDBAIBBQAwDQYJKoZIhvcNAQEBBQAEggIALoHXvsCy7VPEh5eBidXSjHsDeUe8IpeVcb4g/0Amzt8WHMf0'
        'zLfHNgT7l/JwBoTGd7s61tipmdLteLN7mFgYqOb2Af+FwaiPiFAdmE1ft8bmitXoO7V8CMlUfVDqldTVPCDR3azI'
        'G3QM4LXrzhXGq6VISBYeAnOzx9oTQY9v6mxTnKdqWe0wXL/HHs1hC7/nRcY3WHTcCMTHTvc3O4FeeZwLfj7he07f'
        '9G9icBl2TNP+lSjPPsMjgRnL4q0EWi78uYTx2vfIm7s4hgQ2lHBk4M2Wc8fwF1KNEvW+odhjwKZcQEurEBL2hC7s'
        'mIDqN95iJ3oErDSNNxUBEpN05eiMZOI3ywafsxSCCwZfIvwobic2nd3vg1ulie8l8d935oOZ+ptE+/XTNle1u4TT'
        'U2cS0rSG3MnRk/HAOW+zCflE3wauds3+N3WeGSgztpVIwP+m48cE7yRujWDHcGAebbSBrUFkoeuREXYCntUek7oY'
        'dT2L0H7dVDiO4oZu3Vizwk9OhIT7LICIbu9wy1RF0rlJCZ17MmZGUrW7SUbXZh4Ihs7Quq1M7EX2O+Xt+XsuMXI6'
        'dcG/ZwNHQiMf80F3Bw50IZ4lpJECD8+ZkqNGQCjyk0COqGMuQt1x5uKfm0y4LbLv7SBayxYXzuQcR8Dv4L3iN2dp'
        'jFPkvE1d49RLNuU3H/chCP//Mwg='
    ),
}

if __name__ == '__main__':
    main()
