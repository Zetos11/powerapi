# Copyright (c) 2025, Inria
# Copyright (c) 2025, University of Lille
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# * Redistributions of source code must retain the above copyright notice, this
#   list of conditions and the following disclaimer.
#
# * Redistributions in binary form must reproduce the above copyright notice,
#   this list of conditions and the following disclaimer in the documentation
#   and/or other materials provided with the distribution.
#
# * Neither the name of the copyright holder nor the names of its
#   contributors may be used to endorse or promote products derived from
#   this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
# FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
# DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
# SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
# OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
import sys
from datetime import datetime, timezone
from io import StringIO
from powerapi.database.terminal import TerminalOutput
from powerapi.report import PowerReport


class TestTerminalOutput:
    """
    Test class for the terminal output option.
    """
    def test_terminal_driver(self):
        """
        Test to verify the output of the terminal option.
        """
        size = 2 # number of applications to display
        ts1 = int(datetime.now(timezone.utc).timestamp() * 1000)  # milliseconds
        ts2 = ts1 + 500
        ts3 = ts2 + 500

        # Sample data simulating power reports from different applications and RAPL
        lines = {'testPowerReport': [
            {'timestamp': ts1, 'sensor': 'pytest', 'target': 'rapl', 'power': 42.0, 'socket': '0', 'formula': 'RAPL_ENERGY_PKG', 'ratio': 1.0, 'scope': 'cpu'},
            {'timestamp': ts2, 'sensor': 'pytest', 'target': 'rapl', 'power': 43.0, 'socket': '0', 'formula': 'RAPL_ENERGY_PKG', 'ratio': 1.0, 'scope': 'cpu'},
            {'timestamp': ts3, 'sensor': 'pytest', 'target': 'rapl', 'power': 44.0, 'socket': '0', 'formula': 'RAPL_ENERGY_PKG', 'ratio': 1.0, 'scope': 'cpu'},

            {'timestamp': ts1, 'sensor': 'pytest', 'target': 'app1', 'power': 10.5, 'socket': '0', 'formula': '01234', 'ratio': 0.25, 'scope': 'cpu'},
            {'timestamp': ts2, 'sensor': 'pytest', 'target': 'app1', 'power': 11.2, 'socket': '0', 'formula': '01234', 'ratio': 0.2604651162, 'scope': 'cpu'},
            {'timestamp': ts3, 'sensor': 'pytest', 'target': 'app1', 'power': 12.5, 'socket': '0', 'formula': '01234', 'ratio': 0.28409090, 'scope': 'cpu'},

            {'timestamp': ts1, 'sensor': 'pytest', 'target': 'app2', 'power': 21, 'socket': '0', 'formula': '01234', 'ratio': 0.5, 'scope': 'cpu'},
            {'timestamp': ts2, 'sensor': 'pytest', 'target': 'app2', 'power': 20, 'socket': '0', 'formula': '01234', 'ratio': 0.4651162790, 'scope': 'cpu'},
            {'timestamp': ts3, 'sensor': 'pytest', 'target': 'app2', 'power': 18.5, 'socket': '0', 'formula': '01234', 'ratio': 0.4204545454, 'scope': 'cpu'},

            {'timestamp': ts1, 'sensor': 'pytest', 'target': 'app3', 'power': 10.5, 'socket': '0', 'formula': '01234', 'ratio': 0.25, 'scope': 'cpu'},
            {'timestamp': ts2, 'sensor': 'pytest', 'target': 'app3', 'power': 11.8, 'socket': '0', 'formula': '01234', 'ratio': 0.2744186046, 'scope': 'cpu'},
            {'timestamp': ts3, 'sensor': 'pytest', 'target': 'app3', 'power': 13, 'socket': '0', 'formula': '01234', 'ratio': 0.295454545454, 'scope': 'cpu'},
        ]}

        app1_avg_power = (lines['testPowerReport'][3]['power'] + lines['testPowerReport'][4]['power'] + lines['testPowerReport'][5]['power'])/3
        app2_avg_power = (lines['testPowerReport'][6]['power'] + lines['testPowerReport'][7]['power'] + lines['testPowerReport'][8]['power'])/3
        app3_avg_power = (lines['testPowerReport'][9]['power'] + lines['testPowerReport'][10]['power'] + lines['testPowerReport'][11]['power'])/3

        reports_list = []

        for i in lines['testPowerReport']:
            report = PowerReport(
                timestamp=datetime.fromtimestamp(i['timestamp'] / 1000, timezone.utc),
                sensor=i['sensor'],
                target=i['target'],
                power=i['power'],
                metadata=
                {
                    'socket': i['socket'],
                    'formula': i['formula'],
                    'ratio': i['ratio'],
                    'scope': i['scope']
                }
            )
            reports_list.append(report)

        output = StringIO()
        sys.stdout = output # Redirect stdout to capture the terminal output
        db = TerminalOutput() # Instantiate the terminal output driver
        db.connect()
        db.max_size = size
        db.write(reports = iter(reports_list))
        db.disconnect()
        sys.stdout = sys.__stdout__
        output = output.getvalue().split('\n')
        for elt in output:
            print(elt)
        assert(str(app2_avg_power) and 'app2' in output[5])
        assert(str(app3_avg_power) and 'app3' in output[6])
        assert(str(app1_avg_power) and 'app1' not in output[7])
